#!/usr/bin/env python3
"""Bundla cloudflare/functions/ in un singolo _worker.js (Pages advanced mode).

Serve per il deploy via API diretta (connettore Muse / direct upload senza
wrangler): il deployment multipart accetta _worker.js + manifest asset.
Rigenera prima functions/_data/ da data/*.json.
Uso: python3 cloudflare/build_worker.py  -> cloudflare/_worker.js
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CF = ROOT / "cloudflare"
FN = CF / "functions"

for src, dst in [("data/seed.json", "cloudflare/functions/_data/seed.js"),
                 ("data/audio-manifest.json", "cloudflare/functions/_data/manifest.js")]:
    data = json.loads((ROOT / src).read_text(encoding="utf-8"))
    (ROOT / dst).write_text(
        "// GENERATO da %s — non modificare a mano.\nexport default %s;\n"
        % (src, json.dumps(data, ensure_ascii=False, separators=(",", ":"))),
        encoding="utf-8")


def strip_module(text, rename=None):
    text = re.sub(r"^import .*?;\n", "", text, flags=re.M)
    text = re.sub(r"^export \{[^}]*\};\n", "", text, flags=re.M)
    text = text.replace("export default ", "const __default__ = ")
    text = re.sub(r"^export (async function|function|const|let) ", r"\1 ", text, flags=re.M)
    if rename:
        for old, new in rename.items():
            text = re.sub(r"\bfunction %s\b" % old, "function %s" % new, text)
    return text


seed_js = (FN / "_data/seed.js").read_text(encoding="utf-8")
manifest_js = (FN / "_data/manifest.js").read_text(encoding="utf-8")
lib = strip_module((FN / "_lib.js").read_text(encoding="utf-8"))
auth = strip_module((FN / "_auth.js").read_text(encoding="utf-8"))
push = strip_module((FN / "_push.js").read_text(encoding="utf-8"))
state = strip_module((FN / "api/state.js").read_text(encoding="utf-8"),
                     {"onRequestGet": "stateGet", "onRequest": "stateAny"})
progress = strip_module((FN / "api/progress.js").read_text(encoding="utf-8"),
                        {"onRequestPost": "progressPost", "onRequest": "progressAny"})
ingest = strip_module((FN / "api/ingest.js").read_text(encoding="utf-8"),
                      {"onRequestGet": "ingestGet", "onRequestPost": "ingestPost",
                       "onRequest": "ingestAny"})
authapi = strip_module((FN / "api/auth.js").read_text(encoding="utf-8"),
                       {"onRequest": "authAny"})
pushapi = strip_module((FN / "api/push.js").read_text(encoding="utf-8"),
                       {"onRequest": "pushAny"})
notifyapi = strip_module((FN / "api/notify.js").read_text(encoding="utf-8"),
                         {"onRequest": "notifyAny"})

worker = f"""// ImparaPersiano — _worker.js generato da cloudflare/build_worker.py
// (Pages advanced mode: router /api/* + asset statici via env.ASSETS).
{seed_js.replace('export default', 'const seed =', 1)}
{manifest_js.replace('export default', 'const manifest =', 1)}
{lib}
{auth}
{push}
{state}
{progress}
{ingest}
{authapi}
{pushapi}
{notifyapi}
export default {{
  async fetch(request, env, ctx) {{
    const url = new URL(request.url);
    const p = url.pathname;
    const m = request.method;
    try {{
      if (p === '/api/state') return await (m === 'GET' ? stateGet({{ request, env }}) : stateAny());
      if (p === '/api/progress') return await (m === 'POST' ? progressPost({{ request, env }}) : progressAny());
      if (p === '/api/ingest') {{
        if (m === 'GET') return await ingestGet({{ env }});
        if (m === 'POST') return await ingestPost({{ request, env }});
        return await ingestAny();
      }}
      if (p.startsWith('/api/auth/')) return await authAny({{ request, env }});
      if (p.startsWith('/api/push/')) return await pushAny({{ request, env }});
      if (p === '/api/notify') return await notifyAny({{ request, env }});
      if (p.startsWith('/api/')) return json(404, {{ ok: false, error: 'not found' }});
    }} catch (e) {{
      return json(500, {{ ok: false, code: 'server-error', error: 'Errore del server. Riprova tra poco.' }});
    }}
    return env.ASSETS.fetch(request);
  }},
}};
"""
out = CF / "_worker.js"
out.write_text(worker, encoding="utf-8")
print(out, len(worker), "byte")
