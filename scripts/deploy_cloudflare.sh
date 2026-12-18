#!/usr/bin/env bash
# Deploy di ImparaPersiano su Cloudflare Pages (direct upload con wrangler).
#
# Prerequisiti: account Cloudflare collegato (wrangler login, oppure
# CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID nell'ambiente) e wrangler
# installato (npm i -g wrangler, oppure npx wrangler: vedi WRANGLER sotto).
# Nessun segreto viene scritto su disco: INGEST_SECRET si legge solo
# dall'ambiente e si passa a `wrangler pages secret put` via stdin.
#
# Variabili d'ambiente opzionali:
#   INGEST_SECRET     se presente, impostato come secret del progetto Pages
#   KV_NAMESPACE_ID   id di un namespace KV esistente da collegare (IMPARA_KV)
#   SKIP_KV=1         deploy senza KV (progressi solo localStorage, ingest 501)
#   WRANGLER          comando wrangler (default: wrangler, fallback npx wrangler)
#
# Limiti direct upload Pages free: 20.000 file/sito, 25 MiB/file.
# Noi: ~974 file, 20 MB totali, nessun file sopra i 25 MiB. A posto.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CF="$ROOT/cloudflare"
PROJECT="impara-persiano"

WRANGLER="${WRANGLER:-}"
if [ -z "$WRANGLER" ]; then
  if command -v wrangler >/dev/null 2>&1; then WRANGLER="wrangler";
  elif command -v npx >/dev/null 2>&1; then WRANGLER="npx wrangler";
  else echo "ERRORE: wrangler non trovato. Installa: npm i -g wrangler" >&2; exit 1; fi
fi
echo "==> wrangler: $WRANGLER"

# 1. Rigenera i dati bundlati nelle Functions da data/*.json (fonte di verità).
echo "==> Rigenero functions/_data/ da data/*.json"
python3 - "$ROOT" <<'PY'
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
for src, dst in [('data/seed.json', 'cloudflare/functions/_data/seed.js'),
                 ('data/audio-manifest.json', 'cloudflare/functions/_data/manifest.js')]:
    data = json.loads((root / src).read_text(encoding='utf-8'))
    out = ("// GENERATO da scripts/deploy_cloudflare.sh da %s — non modificare a mano.\n"
           "// Bundlato nelle Pages Functions (il runtime Workers non ha fs).\n"
           "export default %s;\n") % (src, json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    (root / dst).write_text(out, encoding='utf-8')
    print('   ', dst, len(out), 'byte')
PY

# 2. Assembla l'output statico: public/ + _headers + _routes.json.
echo "==> Assemblo cloudflare/.dist/"
rm -rf "$CF/.dist"
mkdir -p "$CF/.dist"
cp -R "$ROOT/public/." "$CF/.dist/"
cp "$CF/_headers" "$CF/_routes.json" "$CF/.dist/"
echo "    file: $(find "$CF/.dist" -type f | wc -l | tr -d ' ')"

cd "$CF"

# 3. KV: collega il namespace IMPARA_KV (creandolo se serve).
CONFIG="wrangler.toml"
if [ "${SKIP_KV:-}" = "1" ]; then
  echo "==> SKIP_KV=1: deploy senza KV"
  CONFIG=".wrangler-nokv.toml"
  python3 - <<'PY'
import pathlib, re
src = pathlib.Path('wrangler.toml').read_text()
src = re.sub(r'\[\[kv_namespaces\]\].*?(?=\n#|\Z)', '', src, flags=re.S)
pathlib.Path('.wrangler-nokv.toml').write_text(src)
PY
elif grep -q 'REPLACE_WITH_KV_NAMESPACE_ID' wrangler.toml; then
  KV_ID="${KV_NAMESPACE_ID:-}"
  if [ -z "$KV_ID" ]; then
    echo "==> Creo (o ritrovo) il namespace KV 'impara-persiano'"
    # create fallisce se esiste già: in quel caso si ricava l'id dalla lista.
    OUT="$($WRANGLER kv namespace create impara-persiano 2>&1 || true)"
    KV_ID="$(printf '%s' "$OUT" | grep -oE '[0-9a-f]{32}' | head -1 || true)"
    if [ -z "$KV_ID" ]; then
      OUT="$($WRANGLER kv namespace list 2>/dev/null || true)"
      KV_ID="$(printf '%s' "$OUT" | python3 -c '
import json,sys
try: rows=json.load(sys.stdin)
except Exception: rows=[]
for r in rows:
    if r.get("title","").endswith("impara-persiano") or r.get("title")=="impara-persiano":
        print(r.get("id","")); break
' || true)"
    fi
  fi
  if [ -z "${KV_ID:-}" ]; then
    echo "ERRORE: non riesco a ottenere l'id del namespace KV." >&2
    echo "Crea il namespace a mano (dashboard o 'wrangler kv namespace create impara-persiano')" >&2
    echo "e rilancia con KV_NAMESPACE_ID=<id>, oppure SKIP_KV=1 per deploy senza KV." >&2
    exit 1
  fi
  echo "==> Collego KV $KV_ID in wrangler.toml"
  python3 - "$KV_ID" <<'PY'
import pathlib, sys
p = pathlib.Path('wrangler.toml')
p.write_text(p.read_text().replace('REPLACE_WITH_KV_NAMESPACE_ID', sys.argv[1]))
PY
fi

# 4. Progetto Pages (idempotente: se esiste già, l'errore si ignora).
echo "==> Progetto Pages '$PROJECT'"
$WRANGLER pages project create "$PROJECT" --production-branch main 2>/dev/null \
  || echo "    (progetto già esistente o da creare al primo deploy)"

# 5. Deploy: statico da .dist/, Functions da ./functions (cwd = cloudflare/).
echo "==> Deploy su Cloudflare Pages"
$WRANGLER pages deploy .dist --project-name "$PROJECT" --branch main --config "$CONFIG"

# 6. Secret di ingest (solo da ambiente, mai su disco).
if [ -n "${INGEST_SECRET:-}" ]; then
  echo "==> Imposto il secret INGEST_SECRET"
  printf '%s' "$INGEST_SECRET" | $WRANGLER pages secret put INGEST_SECRET --project-name "$PROJECT"
else
  echo "==> INGEST_SECRET non presente nell'ambiente: ingest resterà chiuso (401)."
  echo "    Per abilitarlo: INGEST_SECRET=... scripts/deploy_cloudflare.sh"
fi

echo "==> Fatto: https://$PROJECT.pages.dev"
