# ImparaPersiano su Cloudflare Pages

Migrazione da Vercel a **Cloudflare Pages** (piano free): banda illimitata,
niente limite di upload giornaliero come quello che ha bloccato il deploy
v1.5 su Vercel. **Live dal 2026-12-16: https://impara-persiano.pages.dev** (v2.0 dal 2026-12-16;
deployment production `ccc7e745-f4fa-4b9a-a1bb-01d6b50208b0`).
KV namespace `impara-persiano` id `<KV_NAMESPACE_ID>`
(binding `IMPARA_KV`, production+preview); `INGEST_SECRET` impostato come
secret del progetto (valore generato casualmente, non registrato: per
usare l'ingest va reimpostato). Vercel resta live come backup (v1.1).

## Come è fatto

```
cloudflare/
  wrangler.toml          progetto Pages "impara-persiano", binding KV
  _headers               noindex + cache (audio immutable, html/js/css must-revalidate)
  _routes.json           solo /api/* passa dalle Functions, il resto è statico
  functions/
    _lib.js              helper condivisi (JSON, bearer, KV)
    _data/seed.js        GENERATO da data/seed.json (seedVersion 5, 14 lezioni)
    _data/manifest.js    GENERATO da data/audio-manifest.json
    api/state.js         GET  /api/state
    api/progress.js      POST /api/progress
    api/ingest.js        GET/POST /api/ingest (POST con Bearer INGEST_SECRET)
  tests/smoke.js         test locali con contesto mock (niente rete)
```

Il frontend (`public/`) non cambia: stesse chiamate `/api/state` e
`/api/progress`, stessa forma di risposta. Il runtime Workers non ha `fs`,
quindi seed e manifest audio viaggiano come moduli JS bundlati nelle
Functions; lo script di deploy li rigenera da `data/*.json` a ogni pubblicazione,
così non restano mai indietro rispetto alla fonte di verità.

La persistenza è **Cloudflare KV** (binding `IMPARA_KV`, chiavi
`farsi:latestLesson`, `farsi:lesson:<data>`,
`farsi:audioManifest`), al posto di Upstash/Vercel KV. Senza KV collegato
l'ingest risponde 501; i progressi account restano su D1. Nota: KV è eventually consistent,
il controllo "non sovrascrivere progressi più recenti" è best-effort.

Limiti direct upload Pages free: 20.000 file/sito e 25 MiB/file.
Noi: ~974 file, 20 MB totali, nessun file sopra i 25 MiB. A posto anche
con molte lezioni quotidiane in più.

## Deploy (metodo usato, senza wrangler)

```bash
cd ~/workspace/farsi-vercel
PYTHONPATH=/tmp/pylibs python3 scripts/deploy_cloudflare_api.py
```

Lo script bundla le Functions in `cloudflare/_worker.js`
(`cloudflare/build_worker.py`, Pages advanced mode), crea via connettore
Muse un API token effimero scoped (Pages Write + KV Write, 2h, revocato a
fine deploy, mai stampato/salvato) e fa il direct upload via API:
upload-token → check-missing → upload asset mancanti → upsert-hashes →
deployment multipart con manifest + `_worker.js` + `_headers` +
`_routes.json`. Serve il modulo Python `blake3`
(`pip install --target /tmp/pylibs blake3`).

### Alternativa wrangler (non usata)

Prerequisiti: account Cloudflare collegato a Muse oppure, da terminale,
`wrangler login` (o `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID`
nell'ambiente) e wrangler installato (`npm i -g wrangler`).

```bash
# dalla root del progetto (~/workspace/farsi-vercel)
INGEST_SECRET=<segreto-generato> scripts/deploy_cloudflare.sh
```

Lo script, in ordine:

1. rigenera `functions/_data/` da `data/*.json`;
2. assembla `cloudflare/.dist/` = `public/` + `_headers` + `_routes.json`;
3. crea (o ritrova) il namespace KV `impara-persiano` e ne scrive l'id in
   `wrangler.toml` — in alternativa `KV_NAMESPACE_ID=<id>` per usarne uno
   esistente, o `SKIP_KV=1` per pubblicare senza KV;
4. crea il progetto Pages se non esiste;
5. `wrangler pages deploy .dist --project-name impara-persiano --branch main`
   (le Functions si prendono da `cloudflare/functions/`);
6. se `INGEST_SECRET` è nell'ambiente, lo imposta come secret del progetto
   via stdin — mai scritto su disco. Senza, l'ingest resta chiuso (401).

Verifica dopo il deploy:

```bash
curl https://impara-persiano.pages.dev/api/state   # ok:true, seedVersion 5, 14 lezioni
```


## Account (v2.0, 2026-12-16) — username, nessuna email, free tier

Sì, fattibile gratis: **D1** (free: 5 GB, ~5M righe lette/giorno,
100k righe scritte/giorno) per utenti/sessioni/progressi/rate-limit,
**Turnstile** (gratis, widget `impara-persiano-auth`, dominio
`impara-persiano.pages.dev`) anti-bot, **Pages Functions** (100k req/giorno
free) per l'API, **KV** resta per lezioni ingestite. Nessun costo finché
si resta in questi limiti (uso personale: ordini di grandezza sotto).

- Binding `IMPARA_DB` → D1 `impara-persiano-auth`
  (id `56cc2422-ddfe-4394-bd1f-9c023cb61b81`), production+preview,
  impostato via API sul progetto Pages. Tabelle: `users`, `sessions`,
  `progress`, `attempts`. Schema creato via API D1.
- `TURNSTILE_SITEKEY` env plain_text (pubblica), `TURNSTILE_SECRET`
  secret del progetto (mai in repo/log). Widget creato via API.
- Endpoint: `POST /api/auth/register|login|logout`, `GET /api/auth/me`.
  Password PBKDF2-HMAC-SHA256 100k iterazioni (tetto massimo del runtime Workers: oltre, deriveBits lancia NotSupportedError), salt per utente; sessione
  opaca 32 byte salvata hashata, cookie HttpOnly/Secure/SameSite=Lax 30gg.
- Anti-spam a strati: Turnstile verificato server-side (fail closed),
  rate limit con chiavi hashate e lockout esponenziale, honeypot, tempo
  minimo di compilazione 2,5s,
  password ≥10 con lettere+numeri, errori generici (niente enumerazione
  utenti), controllo Origin sui POST (CSRF).
- Progressi per account su D1, solo server: da ospite niente viene
  salvato e nessun progresso locale viene migrato al login. La vecchia
  chiave KV `farsi:progress` viene rimossa dallo script di deploy.
- Solo username + password: nessuna email raccolta. Schema v2.0 creato/
  migrato a runtime (`ensureSchema`): eventuali account legacy con email
  scelgono uno username e l'email viene cancellata (`legacy_email=NULL`).
  Al 2026-12-16 gli account esistenti erano 0.
- Cancellazione account: `POST /api/auth/delete` con password + conferma
  ELIMINA, elimina utente/progressi/sessioni.
- **Niente reset password** (scelta utente): disclaimer evidente in
  registrazione/login — password persa = account e progressi persi.
- **Account inattivo >365 giorni cancellato** automaticamente
  (`last_active_at` aggiornato a login/uso, max 1 scrittura/giorno;
  cleanup opportunistico a ogni register/login riuscito, cancella anche
  progressi e sessioni dell'account).
- Il job quotidiano ~7:00 non cambia: stesso
  `scripts/deploy_cloudflare_api.py` (binding/secret restano sul progetto).

## Lezione quotidiana

Il job delle ~7:00 aggiunge la lezione al seed e ripubblica con:
`PYTHONPATH=/tmp/pylibs python3 scripts/deploy_cloudflare_api.py`
(upload incrementale: check-missing carica solo gli asset nuovi).
In alternativa, con KV collegato, la lezione può arrivare via
`POST /api/ingest` con `Authorization: Bearer <INGEST_SECRET>`, come su Vercel.

## Notifiche push (v2.3)

- Pages Functions: `cloudflare/functions/_push.js` (VAPID ES256 +
  RFC 8291 aes128gcm via WebCrypto, zero dipendenze) +
  `api/push.js` / `api/notify.js`, bundlati in `_worker.js` da
  `build_worker.py`. Tabella D1 `push_subscriptions`
  (endpoint PK, user_id, p256dh, auth, created_at, last_seen_at),
  creata da `ensureSchema`/`ensurePushSchema`.
- Secret/env sul progetto Pages (production+preview):
  `VAPID_PRIVATE_KEY` (secret, JWK), `NOTIFY_SECRET` (secret),
  `VAPID_PUBLIC_KEY` + `VAPID_SUBJECT` (plain). Setup una tantum con
  `scripts/setup_push.py`: genera le chiavi, imposta i secret, deploya
  il Worker promemoria, salva `.notify-secret`/`.vapid-public` locali
  (chmod 600, gitignored). La chiave privata non va mai su disco.
- Worker **`impara-persiano-promemoria`** (gratuito): Cron Trigger
  `*/30 * * * *`; a ogni run controlla l'ora Europe/Rome e invia solo
  alle **13:00** e **19:30** locali (DST gestita dal controllo),
  audience `not-done-today`, copy variata pranzo/sera in
  `cloudflare/reminder/entry.js`. Binding D1 `IMPARA_DB` + stessi
  secret VAPID/NOTIFY. `GET /` = health, `POST /run` con Bearer
  `NOTIFY_SECRET` = invio manuale `{slot, audience, title?, body?}`.
  Redeploy codice: `scripts/deploy_reminder_worker.py`
  (`build_reminder.py` bundla `_auth.js`+`_push.js`+entry;
  keep_bindings preserva D1/secret).
- Annuncio nuova lezione 7:00: il job quotidiano, dopo il deploy,
  chiama `POST https://impara-persiano.pages.dev/api/notify` con
  Bearer letto da `.notify-secret` e
  `{"audience":"all","title":"☀️ Nuova lezione: <topic>","body":"...","url":"/"}`.
- Filtro `not-done-today`: progressi server `lastLessonDate`
  (fallback legacy `lastStudyDate`) != data Europe/Rome di oggi.
  Subscription morte (404/410) eliminate in invio; cancellazione
  account e cleanup >365 giorni eliminano anche le subscription.

## Differenze rispetto a Vercel

- URL: `impara-persiano.pages.dev` invece di `impara-persiano.vercel.app`
  (dominio personalizzato collegabile in seguito). I progressi sono
  solo server su D1 per account username.
- Niente limite di upload giornaliero; banda statica illimitata sul free.
- KV integrato gratis al posto di Upstash da configurare a parte.
- Header/cache: `_headers` invece di `vercel.json`, stesse regole.
- `api/` e `scripts/deploy_vercel.py` restano intatti: Vercel continua a
  funzionare finché non si decide il taglio definitivo.

## Rollback

- Cloudflare tiene lo storico dei deploy: dashboard Pages → progetto →
  Deployments → "Rollback" sulla versione precedente.
- Finché Vercel resta attivo, il rollback totale è semplicemente tornare a
  usare https://impara-persiano.vercel.app.

## Test locali

```bash
node cloudflare/tests/smoke.js   # 28 controlli, contesto mock, niente rete
node tests/smoke.js              # suite esistente del progetto
```

Sviluppo locale con wrangler (quando installato):
`cd cloudflare && wrangler pages dev .dist --kv IMPARA_KV`
(dopo aver assemblato `.dist/` con lo script o a mano).
