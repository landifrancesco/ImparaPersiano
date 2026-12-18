# Analisi delle vecchie lezioni di persiano (Elham) — integrazione in ImparaPersiano v1.5

Fonte: `~/workspace/farsi-lessons-source/Farsi/` — 21 lezioni (`.docx`/`.pdf`,
nov 2025 – mag 2026, insegnante "Elham", poi passate in un'AI) + backup del
sito precedente dell'utente (`elham_farsi_backup_2026-05-10.json`: 24 lezioni,
1129 parole, 874 forme uniche). Dettagli lezione per lezione in
`docs/analisi-lezioni-1-11.md` e `docs/analisi-lezioni-12-21-json.md`.

## Verdetto

Materiale **non importabile così com'è**, ma un ottimo serbatoio: temi
concreti sotto l'A2 (casa, cibo, routine, viaggi, feste), cornici frasali
reali (`dust daaram`, `be … raftam`, `daaram … mikonam`, `baayad … beram`),
e coppie colloquiale/formale colte dal vivo. Il sito precedente è stato usato
solo come miniera di vocabolario, non di design. Niente import cieco delle
1129 parole: selezione, correzione e riscrittura in italiano.

## Mappa del curriculum (progressione reale)

1. **Essere e presentarsi** — `hastam/hasti/hast…`, colloquiale `-am/-i/-e`,
   nome, professione, paese, famiglia (`esme man … ast` → `esm-am …-e`).
2. **Gusti e cibo** — `khordan`, pasti (`sobhaane/sobhune`, `naahaar`, `shaam`),
   `dust daaram/nadaaram`, aggettivi di gusto.
3. **Andare** — `raftan` presente/passato, luoghi, trasporti, vacanze.
4. **Avere, dolore, quantità** — `daashtan`, `dard mikone`, `chand taa`.
5. **Passato e routine** — passato regolare, mattina/sera, regali, feste.
6. **Progressivo** — `daaram/daari … mikonam/mikoni` (azione in corso).
7. **Casa e faccende** — `anjaam daadan`, stanze, oggetti, marcatore `raa`.
8. **Università, direzioni, cucina** — biblioteca, avverbi, posizioni.
9. **Nowruz e feste** — auguri, regali, `qabl/ba'd`, cibo delle feste.
10. **Volere e progetti** — `mikhaam/nemikhaam` + congiuntivo, `delam mikhaad`.
11. **Dovere** — `baayad/nabaayad` + congiuntivo, motivo con `chon`.
12. **Ospiti, meteo, umore** — `mehmun`, pioggia/nuvole, `delam gerefte`,
    domande sì/no.

## Errori e incoerenze trovati (con correzione)

- **Traslitterazione incoerente**: `kh/x/ḵ`, `gh/q`, `š/č`, `dust/doost`,
  `emrooz/emruz`, diacritici ā/ī/ū a intermittenza, ezafe non marcata.
  → Normalizzato alla convenzione dell'app (`kh`, `gh`, `ch`, `sh`, vocali
  lunghe doppie, ezafe `-e/-ye`): `emruz`, `khordan`, `mikhaam`.
- **Registro misto senza etichetta**: forme formali (`hastam`, `ast`,
  `miravam`, `raa`, `dar`) accanto a colloquiali (`chetore`, `chie`,
  `misham`, `nemidunam`) senza dire quando usare l'una o l'altra.
  → Ogni frase integrata ha `registro` (colloquiale/formale/entrambi) e,
  dove conta, la `variante` nell'altro registro con nota d'uso.
- **`raa` colloquiale `-ro/-o` mai insegnato** in 11 lezioni, e `raa`
  mancante con oggetti definiti: `rang-e aabi dust daaram`,
  `xāne tamiz kardam` → `khune ro tamiz kardam` (formale: `khaane raa …`).
- **Mescolanze formale+colloquiale**: `aayaa midaani?` (particella formale
  `aayaa` + verbo colloquiale) → `midaani?` colloquiale /
  `aayaa midaanid?` formale.
- **Grammatica usata ma mai spiegata**: ezafe, possessivi `-am`, temi
  verbali, verbi composti, doppia negazione, plurale `-haa`; manca il
  pronome `shomaa` (fondamentale per il formale).
- **Errori veri**: accordo soggetto-verbo `man … mirim` (L18, io + "andiamo")
  → `man … miram`; `nabaayad` tradotto "non ho bisogno di" (L21) — significa
  "non devo/non dovrei", "non serve" è `laazem nist`; `baste` glossato
  "scatola" (L14–15) — scatola è `ja'be`, `baste` è pacco/chiuso;
  `hava sarde ast` (L3) → `hava sarde`;
  `asb khaab ast` → `asb khaabe`; `saa'at hasht` senza ezafe →
  `saa'at-e hasht`; `resturaan rezerv mikonam` → prenotare un tavolo
  (`miz rezerv mikonam`); progressivo sovraesteso (L11); `tamaas gereftan`
  formale senza il colloquiale `zang zadan`.
- **Cultura quasi assente**: mai saluti completi, taarof, Nowruz spiegato,
  pur con `saal-e no`, `aajil`, `anaar`, `farsh`, `soghaati` sparsi.
  → Cultura persiana messa al centro (vedi sotto), senza cornice
  regime/stato islamico.
- **JSON del sito**: numerazione sfasata (lesson-23 = Lezione 21), note a
  volte utili sul registro, a volte fuori posto; esempi in inglese.
  → Vocabolario selezionato, tradotto in italiano, verificato frase per frase.

## Cosa è stato preso, corretto, scartato

**Preso e riscritto** (9 nuove lezioni+storie, giorni 6–14):
Casa e routine · Mangiare e gusti · Andare e viaggiare (Shiraz, Hafez) ·
Adesso e azioni (progressivo) · Ieri e domani (passato, bazaar) ·
Nowruz e feste (haft-sin, eydi, Sizdah Bedar) · Devo e non devo
(`baayad/nabaayad`, `chon`, taarof) · Voglio e progetti (`mikhaam`,
`delam mikhaad`, tahdig/zafferano) · Ospiti e tempo (Yalda, ospitalità).
Ogni lezione: dialogo-Story Elham/Francesco(/Maman), 6 frasi chiave con registro
e varianti, scelte con spiegazione del perché A/B/C, nota di cultura breve,
pattern grammaticale, esercizi generati dal motore esistente.

**Vocabolario curato**: 61 carte nuove nel mazzo di ripasso (totale 153),
deduplicate contro le 38 esistenti, con significati in italiano e registro:
saluti e cortesia (`chetori/chetor hastid`, `merci/mamnunam/sepas` — la
terza è letteraria), chai e cibo, ospiti e casa, tempo, meteo e umore,
Nowruz/Yalda/Hafez, taarof (`qaabeli nadaare`, `cheraa zahmat keshidi?`),
auguri (`safar bekheir`, `khosh begzare`, `movafagh baashi`).
Scadenza di ripasso scaglionata su 12 giorni per non sommergere l'utente.

**Scartato**: import in massa delle 1129 parole; frasi personali dell'utente
nelle lezioni; esempi innaturali o solo scritti; traslitterazione con
diacritici; design/struttura del vecchio sito; qualsiasi cornice da stato
islamico/regime.

## Registro colloquiale/formale (implementato)

- Dati: `registro` + `variante {registro, finglish, tts_fa, nota_it}` su
  frasi e carte (115 carte con registro, 27 con coppia esplicita; 54 frasi
  di lezione nuove con registro).
- Modalità in Profilo: **Colloquiale / Formale / Entrambi** (default
  Entrambi, salvata nei progressi; chip sul percorso). Entrambi = confronto
  con badge; Colloquiale/Formale = esercizi in quel registro, con l'altra
  forma comunque spiegata nel feedback.
- Feedback **"Perché?"**: spiega perché la risposta giusta si dice così e
  perché A/B/C funzionano o no (registro, cortesia, contesto, pattern) —
  es. con un amico `chetori?`, con un anziano `chetor hastid?`;
  `merci` quotidiano, `mamnunam` più caldo/formale, `sepas` letterario;
  `mikhaam` parlato, `mikhaaham` scritto/formale.

## Cultura persiana (implementata)

Nowruz e haft-sin, Yalda (notte più lunga, melograno, Hafez), taarof,
sofreh e ospitalità, chai, ghorme-sabzi/tahdig/zafferano, bazaar, Shiraz
città dei poeti e `faal-e Hafez`, khune-tekaani, leone-e-sole del logo.
Persia come civiltà, mai come stato islamico.

## Audio e progressi

Audio nativo fa-IR (Dilara/Farid, normale+lento) per tutte le nuove frasi e
battute: 483 frasi, 966 MP3, copertura 100% (test). `tts_fa` verificato
contro la traslitterazione corretta; script persiano mai mostrato in UI.
seedVersion 3: merge che aggiunge lezioni/carte senza toccare XP (50),
streak e progressi esistenti. Script riproducibile e idempotente:
`scripts/integrate_elham.py`.
