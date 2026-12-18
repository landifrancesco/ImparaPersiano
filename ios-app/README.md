# ImparaPersiano su iPhone: PWA, sideload, App Store

Tre strade, dalla più semplice alla più "vera". L'app web resta la sorgente:
https://impara-persiano.pages.dev (Cloudflare, v1.6).

## A) PWA — Aggiungi a Home (consigliata) ✅

Gratis, niente account sviluppatore, si aggiorna da sola a ogni lezione
quotidiana, icona leone-e-sole in Home, schermo intero.

1. Apri https://impara-persiano.pages.dev in **Safari** sull'iPhone.
2. Tocca **Condividi** → **Aggiungi alla schermata Home** → **Aggiungi**.
3. Aprila dall'icona: parte a schermo intero come un'app.

Stato PWA verificato (2026-12-16): manifest `standalone` con nome, tema
turchese `#159a9c`, icone 192/512 + maskable, `apple-touch-icon` 180×180,
service worker `public/sw.js` (shell + audio in cache, **mai `/api`**:
stato e progressi sempre freschi). ⚠️ Il service worker è nuovo: va
pubblicato col prossimo deploy web (job quotidiano / chat ImparaPersiano);
finché non è online, la PWA funziona comunque, solo senza cache offline.
Limiti PWA: niente notifiche push affidabili su iOS vecchi, microfono per
gli esercizi di pronuncia funziona in Safari moderno (chiede permesso).

## B) Sideload IPA con AltStore / Sideloadly (Apple ID gratuito)

Un vero `.ipa` installato fuori dall'App Store, firmato col tuo Apple ID.

**Limiti onesti:** la firma gratuita **scade dopo 7 giorni** (poi l'app non
si apre finché non la reinstalli/rinnovi), massimo **3 app** sideloadate
insieme, serve un **PC/Mac** per installare e rinnovare (AltStore può
rinnovare via Wi-Fi se il computer è acceso sulla stessa rete). Con Apple
Developer a pagamento la firma dura 1 anno.

### Come si ottiene l'IPA (qui non c'è macOS)

L'IPA **non è stata compilata in questo ambiente** (Linux, niente Xcode).
Due modi per produrla:

1. **GitHub Actions** (consigliato): metti il progetto in un repo GitHub,
   copia `.github/workflows/ios-unsigned-ipa.yml` alla radice del repo
   (adatta i path se il repo non contiene la cartella `farsi-vercel/`),
   poi Actions → *iOS unsigned IPA* → *Run workflow*. Scarica l'artifact
   `ImparaPersiano-unsigned.ipa`. Il workflow: Node 20 → `npm install` →
   copia `../public` in `www/` → `cap add/sync ios` → aggiunge
   `NSMicrophoneUsageDescription` → `xcodebuild` con
   `CODE_SIGNING_ALLOWED=NO` → impacchetta `Payload/App.app` in `.ipa`.
2. **Un Mac tuo**: `cd ios-app && npm install && npm run add-ios`, apri
   `ios/App/App.xcodeproj` in Xcode, firma col tuo Apple ID personale
   (Signing & Capabilities → Team) e installa sul telefono col cavo.

### Installazione con Sideloadly / AltStore

1. Installa Sideloadly (Windows/Mac) o AltStore (+ AltServer sul computer).
2. Collega l'iPhone, apri Sideloadly, trascina `ImparaPersiano-unsigned.ipa`,
   inserisci il tuo Apple ID (solo nell'app, mai in chat) → **Start**.
   Con AltStore: *My Apps → + → seleziona l'IPA*.
3. Sull'iPhone: Impostazioni → Generali → VPN e gestione dispositivi →
   fidati del tuo Apple ID da sviluppatore.
4. Ogni ~7 giorni ripeti/rinnova prima che scada, o l'app smette di aprirsi.

### Aggiornamenti e lezioni quotidiane — attenzione ⚠️

- **Modalità server URL** (decommenta `server` in `capacitor.config.ts`):
  l'app carica il sito Cloudflare e riceve lezioni nuove e fix **da sola**,
  senza ricostruire l'IPA. È la scelta giusta per il sideload personale.
- **Modalità asset inclusi** (default): shell e audio sono dentro l'IPA
  (~20 MB) e funzionano offline, ma le lezioni nuove **non arrivano**
  finché non ricostruisci e reinstalli l'IPA. Inoltre `public/app.js`
  chiama `/api/state` e `/api/progress` con percorsi relativi e gli audio
  del manifest sono `/audio/…`: da app inclusa serve introdurre un
  `API_BASE = 'https://impara-persiano.pages.dev'` davanti a fetch e audio,
  altrimenti sync progressi e audio delle lezioni nuove si rompono.
  (Non l'ho applicato per non toccare il comportamento web attuale.)

### Microfono / privacy

Gli esercizi "parla e registrati" usano `getUserMedia` + `MediaRecorder`.
Nell'app nativa serve la chiave `NSMicrophoneUsageDescription` in
`Info.plist` (il workflow la inserisce; in Xcode aggiungila a mano):
"ImparaPersiano usa il microfono per gli esercizi di pronuncia."
Le registrazioni restano sul telefono (riproduzione locale), non vengono
inviate a server.

## C) TestFlight / App Store

Richiede **Apple Developer Program: 99 $/anno**, un Mac (o CI macOS) per
build firmata e upload, revisione Apple. Un wrapper che carica solo un sito
remoto rischia il rifiuto (guideline 4.2 "minimum functionality"): per
l'App Store servirebbe la modalità asset inclusi + funzioni native vere.
TestFlight evita la revisione pubblica ma non il costo annuale.
Per uso personale è sproporzionato: A o B bastano.

## File in questa cartella

- `package.json` — Capacitor 6.2.0 pinnato (`core`, `ios`, `cli`), script
  `copy-web` / `sync` / `add-ios`. Dipendenze **non installate** qui.
- `capacitor.config.ts` — `appId: app.imparapersiano`, `webDir: www`,
  modalità server URL documentata.
- `.github/workflows/ios-unsigned-ipa.yml` — build IPA non firmata su
  `macos-latest` (da copiare alla radice del repo GitHub).
- `.gitignore` — `node_modules/`, `www/`, `*.ipa` fuori da git/deploy.

Nessun deploy è stato fatto da questo pacchetto: la web app non è stata
toccata, a parte l'aggiunta del service worker in `public/` (da pubblicare
col prossimo deploy normale).
