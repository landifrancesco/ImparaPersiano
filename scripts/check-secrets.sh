#!/usr/bin/env bash
# Controllo pre-commit/pre-push: blocca segreti e riferimenti privati nella repo
# (la repo puo' diventare pubblica: un segreto committato va ruotato).
set -euo pipefail
cd "$(dirname "$0")/.."
fail=0
# File privati mai tracciati
if git ls-files | grep -E '(^|/)\.env\.|secret|credentials.*\.json$|\.pem$|\.key$' | grep -v -e '^\.env\.example$' -e '^scripts/check-secrets\.sh$'; then
  echo "ERRORE: file privati tracciati da git" >&2; fail=1
fi
# Pattern di segreti e riferimenti privati nei file tracciati (testo)
if git grep -n -I -E 'cfast_[A-Za-z0-9]{20,}|CF_ACCESS_CLIENT_SECRET=[^[:space:]]+|FORGEJO_BOT_TOKEN=[0-9a-f]{20,}' -- . ':!scripts/check-secrets.sh'; then
  echo "ERRORE: possibile segreto o riferimento privato nella repo" >&2; fail=1
fi
[ "$fail" -eq 0 ] && echo "check-secrets: OK"
exit "$fail"
