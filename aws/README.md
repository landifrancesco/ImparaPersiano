# ImparaPersiano su AWS (Lambda + S3 + CloudFront)

Pacchetto di deploy **da zero** dell'app (v1.5) sul tuo account AWS, in
alternativa a Vercel. Niente è stato ancora pubblicato: serve prima il tuo
accesso AWS (vedi sotto). Il vantaggio rispetto a Vercel free: **nessun
limite di upload giornaliero** — `aws s3 sync` carica solo i file cambiati,
quindi la lezione quotidiana si pubblica sempre.

## Architettura

```
                        ┌─────────────────────────────────────────┐
  Browser (iPhone) ───► │ CloudFront (HTTPS, PriceClass_100)      │
                        │  default  /*      ─► S3 privato (OAC)   │
                        │  /api/*           ─► API Gateway HTTP   │
                        └──────────────────────┬──────────────────┘
                                               ▼
                                   Lambda Node 20 (arm64)
                                   seed v1.5 nel pacchetto
                                               ▼
                                   DynamoDB on-demand (opzionale)
                                   progressi + lezioni ingestite
```

- **Sito statico** (`public/`, ~974 file, 20 MB, quasi tutti MP3 fa-IR):
  bucket S3 **privato**, leggibile solo da CloudFront tramite Origin Access
  Control (OAC). Audio con cache `immutable` 1 anno, resto `must-revalidate`
  (gli asset hanno già `?v=` anti-cache).
- **API** (`/api/state`, `/api/progress`, `/api/ingest`): una sola Lambda
  Node 20 dietro **API Gateway HTTP API**, raggiunta tramite behavior
  CloudFront `/api/*` → stessa origine del sito, niente CORS, frontend
  invariato. (Scelta rispetto alla Lambda Function URL: con OAC CloudFront
  le POST richiederebbero l'header `x-amz-content-sha256` dal browser;
  API Gateway evita il problema e aggiunge throttling, per ~1 $/milione di
  richieste.)
- **Persistenza**: DynamoDB on-demand sostituisce Vercel KV (stesse chiavi
  logiche). Se la tabella non c'è (`UseDynamoDB=false`), l'app funziona
  uguale con i progressi solo in `localStorage` e ingest disabilitato,
  come oggi su Vercel senza KV.
- **Regione**: `eu-south-1` (Milano) — la più vicina all'Italia; S3, Lambda,
  API Gateway e DynamoDB ci sono tutti. CloudFront è globale. (Per un
  dominio personalizzato il certificato ACM va creato in `us-east-1`, vedi
  sotto.)
- **Sicurezza**: app aperta a chi ha il link (scelta tua, come su Vercel),
  header `X-Robots-Tag: noindex` come oggi; `POST /api/ingest` protetto da
  `Authorization: Bearer <INGEST_SECRET>` (parametro SAM `NoEcho`, mai nel
  codice).

## File

| File | Cosa |
|---|---|
| `template.yaml` | Infrastruttura AWS SAM (S3, CloudFront, Lambda, API GW, DynamoDB) |
| `lambda/index.js` | Handler API (stessa semantica di `../api/*.js`) |
| `lambda/store.js` | Persistenza DynamoDB opzionale (SDK v3 già nel runtime) |
| `scripts/deploy_aws.sh` | Build + deploy SAM + `s3 sync` incrementale + invalidazione |
| `iam-policy.json` | Policy IAM minima per l'utente/role che fa il deploy |
| `tests/smoke.js` | Test locale della Lambda con eventi mockati |

## Cosa serve da te per andare live

1. **Un account AWS** (se non ce l'hai: aws.amazon.com → crea account;
   serve una carta, ma a questo uso resti a pochi centesimi/mese, vedi costi).
2. **Credenziali per il deploy**, in uno di questi modi (mai incollarle in chat):
   - **Consigliato**: IAM Identity Center (SSO) → `aws configure sso`, poi
     `aws sso login --profile <nome>`.
   - Oppure un utente IAM dedicato con la policy in `iam-policy.json`
     allegata + access key, configurato con `aws configure --profile <nome>`.
     (Per un account personale usato solo da te, anche un utente con
     `AdministratorAccess` + MFA funziona; la policy minima è l'opzione
     più pulita se le credenziali devono essere usate da Muse.)
3. **Strumenti locali**: AWS CLI v2 e AWS SAM CLI
   (`brew install awscli aws-sam-cli` su Mac, oppure gli installer ufficiali).
4. **Un segreto di ingest** generato da te e salvato nel tuo password
   manager: `openssl rand -hex 32`.

Poi il deploy è un comando (dalla radice del progetto):

```bash
export AWS_PROFILE=<profilo>
export INGEST_SECRET=<il segreto generato>
aws/scripts/deploy_aws.sh
```

Lo script: copia seed/manifest nel pacchetto Lambda, fa `sam build` +
`sam deploy` (stack `impara-persiano`, regione `eu-south-1`), sincronizza
`public/` su S3 (solo file cambiati) e invalida la cache CloudFront.
Stampa l'URL finale `https://d….cloudfront.net`. La prima propagazione
CloudFront richiede 5–15 minuti.

> Se Muse deve eseguire il deploy per te, le credenziali devono stare nel
> profilo AWS CLI di questa macchina (o in SSO): non servono chiavi in chat
> e non vanno mai scritte in file del progetto.

## Costi stimati (uso personale, 1 utente)

| Servizio | Uso tipico | Costo/mese |
|---|---|---|
| S3 | 20 MB + poche migliaia di GET | ~0,01 $ |
| CloudFront | PriceClass_100, traffico audio leggero (primi 1 TB/mese gratis nel free tier) | 0 $ |
| Lambda | poche centinaia di invocazioni (1M/mese gratis) | 0 $ |
| API Gateway HTTP | ~1 $/milione di richieste | ~0,00 $ |
| DynamoDB on-demand | poche letture/scritture al giorno | ~0,00 $ |
| **Totale** | | **≈ 0–0,10 $/mese** |

Attenzione solo a non lasciare risorse dimenticate: imposta un **AWS Budget**
con alert a, diciamo, 5 $/mese (console → Billing → Budgets) per dormire
tranquillo.

## Lezione quotidiana (job delle ~08:00)

Due strade, come su Vercel:

1. **Ingest via API** (niente redeploy): `POST /api/ingest` con Bearer
   `INGEST_SECRET` e la nuova lezione → salvata in DynamoDB e servita da
   `/api/state`. Gli eventuali nuovi MP3 vanno caricati su S3
   (`aws s3 sync public/audio s3://<bucket>/audio`) e referenziati
   nell'`audioManifest` dell'ingest.
2. **Redeploy completo**: aggiorna seed/audio in locale e rilancia
   `aws/scripts/deploy_aws.sh` — incrementale, carica solo il nuovo.

## Differenze rispetto a Vercel

- **URL**: `https://d….cloudfront.net` invece di `impara-persiano.vercel.app`
  (dominio personalizzato possibile, vedi sotto). I progressi in
  `localStorage` sono legati all'origine: sul nuovo dominio ripartirebbero
  dal seed (50 XP) a meno di averli salvati via `/api/progress` su DynamoDB
  e riletti da `/api/state` — con la tabella attiva la sincronizzazione
  copre il cambio di dominio.
- Niente KV/Upstash: DynamoDB fa lo stesso lavoro.
- Niente limiti di upload giornalieri; in compenso il primo deploy
  CloudFront è lento (5–15 min) e gli aggiornamenti passano da
  invalidazione cache (automatica nello script).

## Dominio personalizzato (opzionale)

1. Registra/usa un dominio (Route 53 o altro registrar).
2. Certificato ACM **in `us-east-1`** per il dominio (validazione DNS).
3. Aggiungi al template `Aliases` + `ViewerCertificate` (ACM) alla
   distribuzione e un record DNS ALIAS/CNAME verso il dominio CloudFront.
   Costo: dominio ~10–15 $/anno, certificato gratis.

## Spegnere tutto (teardown)

```bash
aws s3 rm s3://impara-persiano-site-<account-id> --recursive
sam delete --stack-name impara-persiano --region eu-south-1
```

(Il bucket va svuotato prima: CloudFormation non cancella bucket non vuoti.
`sam delete` rimuove anche la tabella DynamoDB con progressi/lezioni
ingestite: esportali prima se ti servono.)

## Validazione locale (già eseguita)

- `node --check` su handler/store/test e `bash -n` sullo script: OK.
- `node aws/tests/smoke.js`: **17/17** — state (seedVersion 3, 14 lezioni),
  progress senza/con store, ingest 401 senza Bearer, 501 senza tabella,
  salvataggio e rilettura con store simulato.
- `template.yaml` parsato come YAML: OK. **SAM CLI e AWS CLI non sono
  installati in questo ambiente**, quindi `sam validate`/`sam build` non
  sono stati eseguiti: vanno fatti alla prima occasione con gli strumenti
  installati, prima del deploy vero.
