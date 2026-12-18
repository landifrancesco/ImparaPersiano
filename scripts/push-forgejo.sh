#!/usr/bin/env bash
# Push del branch main sulla repo Forgejo privata dell'utente.
# Segreti in .env.forgejo-sync (permessi 600, gitignored): mai committarli.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a
# shellcheck disable=SC1091
source .env.forgejo-sync
set +a
./scripts/check-secrets.sh
export GIT_TERMINAL_PROMPT=0
git -c credential.helper= \
  -c credential.helper='!f() { echo "username=$FORGEJO_BOT_USER"; echo "password=$FORGEJO_BOT_TOKEN"; }; f' \
  -c "http.https://$FORGEJO_HOST/.extraHeader=CF-Access-Client-Id: $CF_ACCESS_CLIENT_ID" \
  -c "http.https://$FORGEJO_HOST/.extraHeader=CF-Access-Client-Secret: $CF_ACCESS_CLIENT_SECRET" \
  -c http.userAgent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36' \
  push "$@" "https://$FORGEJO_HOST/$FORGEJO_BOT_USER/impara-persiano.git" main
