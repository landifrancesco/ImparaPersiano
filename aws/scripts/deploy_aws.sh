#!/usr/bin/env bash
# Deploy ImparaPersiano su AWS (SAM + S3 sync + invalidazione CloudFront).
# Idempotente e incrementale: aws s3 sync carica solo i file cambiati
# (niente limite upload giornaliero come Vercel free).
#
# Credenziali: SOLO da profilo AWS CLI / SSO / variabili standard
# (AWS_PROFILE, AWS_ACCESS_KEY_ID, ...). Questo script non le legge,
# non le stampa e non le salva da nessuna parte.
#
# Uso:
#   export AWS_PROFILE=<profilo>            # oppure aws sso login
#   export INGEST_SECRET=<segreto>          # opzionale ma consigliato
#   aws/scripts/deploy_aws.sh
# Variabili opzionali: AWS_REGION (default eu-south-1), STACK_NAME
# (default impara-persiano), USE_DYNAMODB (default true).
set -euo pipefail

cd "$(dirname "$0")/../.."          # radice progetto farsi-vercel/
AWS_DIR="aws"
STACK_NAME="${STACK_NAME:-impara-persiano}"
export AWS_REGION="${AWS_REGION:-eu-south-1}"
export AWS_DEFAULT_REGION="$AWS_REGION"
USE_DYNAMODB="${USE_DYNAMODB:-true}"

for cmd in aws sam; do
  command -v "$cmd" >/dev/null 2>&1 || {
    echo "ERRORE: '$cmd' non trovato. Installa AWS CLI v2 e AWS SAM CLI (vedi aws/README.md)." >&2
    exit 1
  }
done

# Verifica credenziali senza stamparle (fallisce se non configurate).
aws sts get-caller-identity --query Account --output text >/dev/null
echo "Account AWS OK, regione $AWS_REGION, stack $STACK_NAME"

# Seed/manifest compressi dentro il pacchetto Lambda (copie generate,
# escluse da git via aws/.gitignore).
mkdir -p "$AWS_DIR/lambda/data"
cp data/seed.pack.json data/audio-manifest.pack.json "$AWS_DIR/lambda/data/"

PARAMS="UseDynamoDB=$USE_DYNAMODB"
if [ -n "${INGEST_SECRET:-}" ]; then
  PARAMS="$PARAMS IngestSecret=$INGEST_SECRET"
else
  echo "ATTENZIONE: INGEST_SECRET non impostata: POST /api/ingest restera' 401."
fi

sam build --template-file "$AWS_DIR/template.yaml" --build-dir "$AWS_DIR/.aws-sam/build"
sam deploy \
  --template-file "$AWS_DIR/.aws-sam/build/template.yaml" \
  --stack-name "$STACK_NAME" \
  --region "$AWS_REGION" \
  --resolve-s3 \
  --capabilities CAPABILITY_IAM \
  --no-confirm-changeset \
  --no-fail-on-empty-changeset \
  --parameter-overrides $PARAMS

# Output dello stack (bucket, distribuzione, URL).
get_output() {
  aws cloudformation describe-stacks --stack-name "$STACK_NAME" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text
}
BUCKET="$(get_output SiteBucketName)"
DIST_ID="$(get_output DistributionId)"
SITE_URL="$(get_output SiteUrl)"

# Statico: audio immutable (nomi hash, cache 1 anno), resto revalidate
# (app.js/style.css hanno gia' ?v= anti-cache in index.html).
aws s3 sync public/audio "s3://$BUCKET/audio" --delete \
  --cache-control "public, max-age=31536000, immutable"
aws s3 sync public "s3://$BUCKET" --delete --exclude "audio/*" \
  --cache-control "public, max-age=0, must-revalidate"
# Il manifest PWA va servito col content-type giusto.
aws s3 cp public/manifest.webmanifest "s3://$BUCKET/manifest.webmanifest" \
  --content-type "application/manifest+json" \
  --cache-control "public, max-age=0, must-revalidate"

# Invalidazione: "/*" conta come 1 path (primi 1000/mese gratis).
aws cloudfront create-invalidation --distribution-id "$DIST_ID" \
  --paths "/*" --query "Invalidation.Id" --output text >/dev/null

echo "Fatto: $SITE_URL"
echo "Nota: la prima distribuzione CloudFront puo' impiegare 5-15 minuti a propagarsi."
