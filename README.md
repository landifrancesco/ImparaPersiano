# ImparaPersiano

**Versione: v3.17** · **Provala subito: https://impara-persiano.pages.dev**

Web app tipo Duolingo per imparare il **persiano parlato** partendo
dall'italiano: traslitterazione latina a schermo (niente alfabeto
persiano), voce nativa fa-IR (femminile/maschile, normale e lenta),
lezioni a percorso con 3 cuori, Stories a fumetti con Elham e
Francesco, registro formale/informale spiegato, parole cliccabili con
traduzione, cultura persiana. Ogni giorno alle **7:00** (ora italiana)
si aggiunge una lezione nuova, con difficoltà crescente.

**Fatta con l'AI**: codice, lezioni, audio e deploy sono stati creati e
vengono mantenuti da **Muse** (agente AI di Meta), a partire dalle
lezioni di persiano dell'autore. Contenuti generati con AI: possono
contenere errori.

## Usarla sul telefono (web app + notifiche)

1. Apri https://impara-persiano.pages.dev e registrati gratis
   (**solo username + password, nessuna email**; lezioni bloccate per
   gli ospiti, progressi salvati sull'account).
2. Installala come web app: su iPhone Safari → Condividi → "Aggiungi
   alla schermata Home"; su Android Chrome → menu → "Installa app".
3. Apri l'icona dalla Home, accedi e attiva le notifiche in
   **Profilo → Notifiche**: avviso alle 7:00 per la nuova lezione,
   promemoria 13:00/19:30 solo se non l'hai ancora fatta.

Attenzione: niente recupero password (nessuna email raccolta): se perdi
la password perdi account e progressi. Account inutilizzati per oltre
1 anno vengono cancellati. Privacy:
https://impara-persiano.pages.dev/privacy.html

## Come è fatta / deploy come l'originale

Tutto su **piani gratuiti**, niente server da mantenere:

- **Cloudflare Pages** (free): sito statico `public/` + Functions
  `cloudflare/functions/` per le API (`/api/state`, auth, progressi,
  notifiche). Deploy: `scripts/deploy_cloudflare_api.py`
  (dettagli in `cloudflare/README.md`).
- **Cloudflare D1** (free): account (password hashate PBKDF2),
  progressi, iscrizioni push. **KV** (free): stato/ingest lezioni.
- **Cloudflare Turnstile** (free): anti-bot su registrazione/login.
- **Worker Cloudflare** (free, cron): promemoria push 13:00/19:30
  (`scripts/deploy_reminder_worker.py`); chiavi VAPID come secret.
- **Audio**: MP3 generati una volta con voci native fa-IR
  (Microsoft Edge TTS) e serviti come file statici: a runtime nessun
  servizio vocale.
- Secret (Turnstile, VAPID, ingest, notifiche) solo come secret
  Cloudflare / file privati locali, mai nella repo: vedi
  `.env.example` e `scripts/check-secrets.sh`.

Per redeployarla da zero: crea progetto Pages + D1 + KV + widget
Turnstile sul tuo account Cloudflare, imposta binding e secret con i
nomi in `.env.example`/`cloudflare/wrangler.toml`, poi lancia lo script
di deploy. Test: `node tests/smoke.js` e
`node cloudflare/tests/smoke.js`.

Logo: medaglione con anello oro che fonde le due bandiere — metà
sinistra bandiera italiana, metà destra vecchia bandiera persiana —
con al centro l'emblema storico del Leone e Sole (Shir-o-Khorshid),
da Wikimedia Commons "State flag of Iran (1964–1980).svg", pubblico
dominio; composizione originale.

