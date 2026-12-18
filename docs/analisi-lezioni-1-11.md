# Analisi lezioni vecchie 1–11 per ImparaPersiano

> Fonte: testi estratti in `/tmp/farsi-lessons-txt/Lezione_*.txt`, da `~/workspace/farsi-lessons-source/Farsi/*.docx` (20/11/2025–11/01/2026).
> Obiettivo: decidere cosa integrare in un'app tipo Duolingo italiano → persiano **parlato**, livello sotto A2, con modalità colloquiale/formale spiegata e quiz che a volte spiegano perché A/B/C si possono dire.
> **Non è materiale da importare così com'è.** È un buon serbatoio di temi, frasi personali e coppie di registro, ma va riscritto: glosse in inglese, traslitterazione incoerente, registro misto senza avviso e parecchi esempi innaturali.

## Verdetto in breve

**Buono / riusabile**

- Progressione tematica molto concreta e personale: presentarsi, colori, cibo, meteo, andare, avere/dolori, gusti, età, casa/pulizie, shopping, routine/orari, celebrare/vedere, vacanze/preferenze, presente progressivo. È esattamente il vocabolario di sopravvivenza sotto A2.
- Molte **coppie colloquiale/formale già presenti** (vedi tabella sotto): sono il valore aggiunto principale rispetto a un corso generico e vanno promosse a funzione dell'app (toggle registro), non lasciate come note sparse.
- Cornici frasali produttive: `man … hastam / nistam`, `man … dust dāram / nadāram`, `man be … raftam / miravam`, `man … dāram / nadāram / dāshtam`, `chon …`, `vaqti …`, `ruzi … bār`, `dāram … mikonam`. Perfette per esercizi misti (ascolto, riordino, scelta, produzione) su un nodo-path.
- Alcune distinzioni lessicali fini e corrette: `qadimi` (vecchio per oggetti) vs `pir` (vecchio per persone) L2; `khoshmaze` vs `badmaze` vs `bāmaze` L2; `chāq` scortese vs `ezāfe vazn dāram` cortese L9; scala dei gusti L10 (`āšeq-e … hastam` > `alāqe dāram` > `xošam mi-āyad` > `badam mi-āyad` > `motanafferam`).
- Routine e orari L8: la lezione più “app-ready” di tutte.

**Da scartare o rifare da zero**

- Glosse **in inglese** e colonna “Pronuncia (semplice)” tarata sull'inglese (`dee-rooz`, `doost`, `khoo-be`): per un italiano insegna vocali sbagliate. L'app deve dare significato in italiano e audio nativo; la traslitterazione deve bastare da sola.
- Tabelle-dizionario scaricate in blocco (10 colori L1, 11 gusti/snack L5, oggetti di casa L9): in Duolingo si introducono 5–8 parole per nodo, dentro frasi.
- Nomi casuali senza riuso: `parvāne` farfalla L4, `fil` elefante L2, `qārch` funghi L5, `jāmedādi` astuccio L5, `filter`/`benzin` L7, `kashk` senza spiegazione L7.
- Lessico astratto/avanzato L11 (`mosāhebe-ye kāri` colloquio, `erā'e` presentazione, `e'terāz`/`tazāhorāt` protesta/manifestazioni, `ezdevāj` matrimonio, `mo'āyene kardan` visitare medicalmente): fuori livello, da rimandare a unità B1 o a “frasi personali” opzionali. In particolare “sono andato a Padova a protestare” non è materiale core.
- Esempi personali datati/non generalizzabili come modello (`man ahle Ālmān hastam`, `man har sāl be Irān miravam`, `ruzi yek bār be kelās-e fārsi miravam`, fidanzata in quasi ogni lezione): vanno personalizzati o neutralizzati, non insegnati come verità.

## Problemi sistematici (valgono per tutte le lezioni)

### 1. Traslitterazione incoerente — da normalizzare prima di qualsiasi import

Lo stesso suono è scritto in 2–3 modi, a volte nella stessa lezione:

| Suono | Varianti nella fonte | Esempi | Standard consigliato app |
|---|---|---|---|
| خ | `kh` / `x` / `ḵ` | `khub / ḵub` L1, `xāne` L3–L4 vs `khāne` L2, `xordam` vs `khordam`, `xoš` L10 vs `khoshhāl` L1 | sempre `kh` |
| غ / ق | `gh` / `q` intercambiabili | `ghermez / qermez` L1, `qazā` L3/L5 vs `ghazā` L2, `soqāti` L7, `qahve / ghave` L3 | sempre `gh` nel parlato (a Teheran i due suoni sono fusi); nota dizionario opzionale |
| ش / چ | `sh`/`ch` poi `š`/`č` | `dočarxe` L4, `āteš-bāzi`, `xošbu`, `hašare` L10 | sempre `sh` / `ch` |
| دوست | `dust` / `doost` | `dust dāram` ma `doost-dokhtar`, `doostam` L9–L10 | sempre `dust`, `dust-dokhtar`, `dustam` |
| Vocali lunghe | ā/ī/ū a intermittenza | `lotfan / lotfān` L1 (corretto: `lotfan`, a breve), `diruz / dīruz` (corretto: `diruz`), `sib` per `sīb`, `emruz` per `emruz` ok ma `khub` per `khub` | ā ī ū sempre e solo dove lunghe; accettare varianti senza macron nella digitazione |
| Ezafe | scritto `esme`, `ahle`, `shoghl-e`, `qazā-ye` senza regola | `esme man` L2, `ahle Ālmān` L1 vs `mohandes-e barq` L2, `āxar-e hafte` L7 | sempre con trattino: `esm-e man`, `ahl-e`, `qazā-ye tond`; ezafe insegnata esplicitamente presto (vedi sotto) |

La nota iniziale “`gh/q` = r francese” è fuorviante: è un suono gutturale uvulare, non la r francese; e “`kh` = ch di Bach” va bene solo come prima approssimazione. Nell'app: audio nativo + una riga “kh/g h si fanno in gola”, niente fonetica inglese.

### 2. Registro misto senza etichetta — il difetto più grave per un'app di parlato

La fonte mescola nella stessa frase forme da scritto formale e forme colloquiali, senza dirlo. Chi impara produce un persiano che nessun nativo dice così.

- `hastam / ast / nist` (formale/scritto) ovunque, anche accanto a `chetore?`, `chie?`, `to ro`, `misham`, `nemidunam` (colloquiale): es. L1 `hālet chetore?` ma `man emruz khub hastam`; L8 `bidār misham` ma `vaqti khoshhāl hastam`.
  - Parlato da insegnare come default: `man …-am`, `u …-e`, `… nistam / nist`; formale in toggle: `hastam / ast`.
- Verbi in forma formale: `miravam / miravi` L4, `dārad` L5, `mikonad` L11, `xošam mi-āyad` L10, `nemidānam` L8 — accanto a `nemixore` (3ª pers. colloquiale, L3) e `misham` (L8) senza paradigma.
  - Parlato: `miram / miri / mire`, `dāre`, `mikone`, `khosh-am miād`, `nemidunam`.
- `rā` formale usato dove il parlato vuole `-ro/-o`: `xāne rā tamiz mikonam` L7/L11 → parlato `khune-ro tamiz mikonam`; `tavalodam rā jashn migiram` L9 → `tavalodam-o jashn migiram`; `omlet rā bishtar dust dāram` L11 → `omlet-o bishtar dust dāram`. La forma colloquiale di `rā` **non è mai insegnata** in 11 lezioni: è la lacuna grammaticale n. 1 da colmare.
- `dar` formale per “in/a casa” (`man dar xāne hastam` L3, `dar bānk` L11) vs parlato `tu khune-am`, `tu bānk`. Idem `be` spesso omesso nel parlato (`miram daryā`, `miram safar`) ma la fonte lo mette sempre (`be daryā miravam` L6, `be safar miravam` L7).

**Conseguenza per l'app:** default = parlato; ogni frase ha una variante formale etichettata; i quiz “perché A e B si possono dire” usano proprio queste coppie (registro, definitezza, enfasi). Mai presentare `hastam`+`chetore` come unica risposta corretta.

### 3. `rā` mancante o incoerente

`rā` viene introdotto solo in L7, dopo sei lezioni di `dust dāram` senza oggetto marcato, e senza la regola definitezza/genericità:

- Corretto senza `rā` (generico/indefinito): `man sib dust dāram` “mi piacciono le mele (in generale)” L1, `man gāhi sib mixaram` L7, `man ketāb mixaram` L7. Va spiegato, altrimenti l'allievo mette `rā` ovunque o mai.
- Manca `rā/-ro` con oggetto definito/specifico: `man rang-e ābi dust dāram` L1 → `rang-e ābi-ro dust dāram`; `man kelās-e fārsi dust dāram` L7, `man varzesh dust dāram` L7, `man Formul 1 dust nadāram` L7, `man atr dust dāram` L10 → tutti con `-ro`.
- Incoerenza interna L11: `dāram xāne rā tamiz mikonam` ma due righe sotto `man xāne tamiz kardam` (senza `rā`) tradotto uguale “ho pulito la casa” → `khune-ro tamiz kardam`.
- Template incompleti L7: `man … dust dāshtam va xaridam` “mi piaceva … e l'ho comprato” senza pronome oggetto → `dust-esh dāshtam va kharidam-esh`; `chon dust dāram` L7 senza oggetto → `chon safar-o dust dāram`; `ketāb mixaram chon niyāz dāram` L7 → `chon beh-esh niyāz dāram` / parlato `lāzem-esh dāram`.

### 4. Grammatica usata ma mai insegnata

- **Ezafe** onnipresente dal L1 (`shoghl-e man`, `rang-e ābi`, `mohandes-e barq`, `takht-e man`, `āxar-e hafte`, `sā'at-e hasht`, `kelās-e fārsi`, `āšeq-e safar`, `bādām-e zamini`, `qazā-ye tond`, `mosāhebe-ye kāri`) e mai spiegata. In L4 perfino omessa dove serve: `sā'at hasht be kelās raftam` → `sā'at-e hasht …` (corretto poi in L8).
- **Suffissi possessivi** `-am` mai spiegati, e ambigui per un principiante: `dustam` mio amico, `dastam` la mia mano, `suratam`, `modiram`, `tavalodam`, `hamkāram`, `mādaram`, `dust-dokhtaram`, `khānevāde-am`, `xodam` me stesso. Da insegnare come mini-sistema (`-am/-et/-esh`) entro L3-equivalente.
- **Paradigmi verbali assenti:** quasi solo 1ª singolare; 2ª/3ª compaiono a sorpresa (`dust dāri` L1, `nemixore` L3, `dārad` L5, `miravi` L4, `mixori/minushi/mizani` L8, `mikoni` L11, `mikonad` L11). Mai detto che il presente si fa con un tema diverso dall'infinito: `khordan→khor-`, `raftan→rav-/ro-`, `kharidan→khar-`, `shostan→shur-`, `pokhtan→paz-`, `didan→bin-`, `gereftan→gir-`, `zadan→zan-`, `nushidan→nush-`, `khābidan→khāb-`. Senza questo, ogni verbo è da memorizzare a pezzi.
- **Verbi composti** (`kār kardan`, `varzesh kardan`, `tamiz kardan`, `dush gereftan`, `mesvāk zadan`, `jashn gereftan`, `tamās gereftan`, `yād gereftan`, `komak kardan`, `esterāhat kardan`) usati come se fossero ovvi: va detto che la parte che si coniuga è la seconda.
- **Pronomi incompleti:** solo `man/to/u`. Mancano `shomā` (Lei, indispensabile per cortesia/ta'ārof), `mā`, `unā`. `u` è lui/lei senza genere: va detto subito, è un vantaggio per un italiano.
- **Doppia negazione** corretta ma mai spiegata: `hargez … nemixoram` L3, `hichi nemixoram/naxordam` L4–L5. Un italiano la legge come errore; va marcata come regola (“in persiano la negazione si ripete”).
- **Plurale `-hā`** introdotto in silenzio L9–L10 (`boshqābhā`, `zarfhā`, `hašare-hā`) e plurale arabo formale `hašarāt` L10 senza regola.
- **Ordine di presentazione discutibile:** passato `budam/xordam` già in L1 prima del presente; `rā` in L7; progressivo `dāram …` in L11 pur essendo frequentissimo nel parlato; numeri solo frammenti in L6 (26, 33, 40, 61, 70) senza 1–20, che servono per ore/prezzi/età; giorni della settimana: solo `yekshanbe` domenica L2.

### 5. Cultura: quasi assente

In 11 lezioni non ci sono saluti (`salām`, `khodāhāfez`, `merci/mamnun`, `bebakhshid`, `bale/na` — **mai insegnati!**), non c'è ta'ārof, non c'è Nowruz (eppure L9 ha `sāl-e no` e L10 `āteš-bāzi` fuochi d'artificio, L5 `ājil`/`anār`, L9 `farsh` tappeto, L7 `soqāti`: tutti ganci culturali sprecati). La cultura persiana va aggiunta dall'app: Nowruz/haft-sin, Yaldā (anār, ājil), chāy e ospitalità (`mehmāni` L4), bāzār, poesia, cucina — cultura persiana, non stato islamico, come richiesto. Esempio da non usare come modello culturale: `sosis-e xuk` salsiccia di maiale L5 (in Iran il maiale non si trova; frase personale, non da insegnare).

---

## Coppie colloquiale / formale già insegnate nella fonte

Queste sono da promuovere a sistema nell'app (default parlato, toggle formale, spiegazione nel quiz):

| Colloquiale (parlato) | Formale / scritto | Dove | Nota |
|---|---|---|---|
| `esme to chie?` | `esme to chist?` | L1 | meglio parlato: `esm-et chie?` |
| `hālet chetore?` | — (manca `hāl-e shomā chetor ast?`) | L1 | aggiungere forma con `shomā` |
| `man to ro dust dāram` | `man to rā dust dāram` (implicito) | L1 | unico `-ro` di tutte le lezioni: va generalizzato |
| `khāne / xune` | `khāne` | L2, L7 | trascrivere `khune` |
| `kuchak / kuchik / kuchulu` | `kuchak` | L2 | `kuchulu` = piccolino/caro, non semplice “piccolo” |
| `bādemjān / bādemjun` | `bādemjān` | L2 | pattern `-ān → -un` da generalizzare: `nān/nun`, `dandān/dandun`, `khāne/khune` |
| `nān / nun` | `nān` | L3 | idem |
| `havā āftābiye / abriye / bāruniye / barfiye / khube` | `havā … ast` | L3 | ottimo modello di `-e` colloquiale |
| `miravam / miram`, `nemiravam / nemiram` | `miravam` | L4 | mancano `miri/mire` |
| `chi xordi?` / `che xordi?` | `che xordi?` | L6 | nel parlato quasi solo `chi xordi?` |
| `chand sālete?` / `chand sāl dāri?` / `chand sālat ast?` | `chand sālat ast?` | L6 | tripletta esemplare per quiz A/B/C |
| `ruz-e khubi dāshte bāshid` (Lei) | — | L2 | coppia con `… bāshi` (tu) L7: ottima |
| `āxar-e hafte-ye khubi dāshte bāshi` | — | L7 | idem |
| `bidār misham` | `bidār mishavam` | L8 | coppia dichiarata: modello da replicare |
| `nemidānam / nemidunam` | `nemidānam` | L8 | pattern `-ā- → -u-`: `mikhābam` resta, `midānam→midunam` |
| `hichi` | `hich chiz` (mai dato) | L4–L5, L8 | aggiungere formale |
| `hašare-hā` | `hašarāt` | L10 | plurale parlato vs formale |
| `kādo` | `hedye` (mai dato) | L8 | aggiungere |
| `hamini ke hast` “è quello che è” | — | L11 | idiom colloquiale: tenere come frase-bonus |
| `dāri chi-kār mikoni?` | — | L11 | progressivo colloquiale: tenere |

**Coppie fondamentali che mancano e vanno aggiunte:** `hastam/-am`, `ast/-e`, `miravam/miram` (completare paradigma), `dārad/dāre`, `mikonad/mikone`, `mi-āyad/miād`, `rā/-ro/-o`, `dar/tu`, `shomā/to`, `mādar/māmān`, `pedar/bābā`, `dandān/dandun`, `zang zadan` (telefonare, parlato) vs `tamās gereftan` (formale), `lāzem dāram` vs `niyāz dāram`, `merci` vs `mamnun`, `khodāhāfez` vs `khodāfez`.

---

## Lezione per lezione

### L1 (20/11/2025) — Presentarsi, sentimenti, colori

- **Tema:** espressioni base e tempo (`lotfan`, `diruz`, `emruz`, `khub`), presentarsi/lavoro/provenienza, sentimenti/preferenze, frutta/animali/sonno, 10 colori, domande utili.
- **Grammatica (implicita):** `man … hastam/nistam`, `man ahl-e … hastam`, `man … dust dāram`, passato `budam` (`diruz khaste budam`), `khoshhālam` (unica forma contratta, non spiegata), ezafe in `shoghl-e man`, `rang-e ābi`.
- **Vocabolario chiave (traslitterazione fonte):** `lotfan`, `diruz`, `emruz`, `khub`, `kārmand`, `shoghl`, `moallem`, `modir`, `āshpaz`, `ahl-e`, `Ālmān`, `khoshhāl`, `nārāhat`, `hālet chetore?`, `golābi`, `sib`, `sag`, `asb`, `khāb`, colori `sabz ghermez nārenji zard ābi banafsh surati qahve'i tusi siyāh sefid`, `esme to chist?/chie?`, `ahl-e kojā hasti?`, `che rangi dust dāri?`
- **Cultura:** nessuna. `Ālmān`/Fabio: personalizzare in `Itāliyā`.
- **Errori / innaturale:**
  - `lotfan do-bāre begu` “ripeti, per favore”: `begu` è imperativo tu; cortese `lotfan dobāre begid` o `tekrār konid`. Da insegnare subito la coppia tu/Lei.
  - `man emruz khub hastam` → parlato `emruz khubam`; per “sto bene” meglio `hālam khube`. `khub` da solo è ambiguo (buono/bravo/bene).
  - `asb khāb ast` “il cavallo dorme” innaturale: `asb khābide` / colloquiale `asb khābe`. `khāb` è sostantivo “sonno/sogno”.
  - `man kam qahve'i dust dāram` “il marrone mi piace poco”: ordine e senso da rifare → `rang-e ghahvei-ro kam dust dāram` / più naturale `kheyli dust nadāram`. `kam` è avverbio di quantità, non va lì.
  - `shoghl-e man jāleb ast` → parlato `shoghl-am jālebe`.
  - `esme to chist?` formale-scritto; parlato `esm-et chie?`. `ahl-e kojā hasti?` → parlato `ahl-e kojāyi?`
  - Traslitterazione: `lotfān`, `dīruz`, `ḵub` sbagliate/incoerenti; `ghermez/qermez`, `qahve'i/qahvei` doppie forme senza criterio.
- **Riuso app:** nodo 1 “Ciao, sono…” (saluti aggiunti + `esm-am …-e`, `ahl-e Itāliyā-am`, `hālet chetore? — khubam, merci`) e nodo colori con `che rangi dust dāri?`. Scartare: animali/sonno in questa sede (`sag/asb/khāb` rimandare), 10 colori in blocco (5+5).

### L2 (23/11/2025) — Essere, professioni, casa, famiglia, cibo

- **Tema:** `esm-e man … ast`, `u … ast/nist`, professioni, stato fisico + `chon`, casa/mobili/aggettivi, età/famiglia, cibo/gusto/umore, varie.
- **Grammatica:** essere 3ª pers., ezafe a catena (`mohandes-e mohit-e zist`), `chon` perché, possessivo in `takht-e man`, `khāne-ye man`, `dokhtar-e man`.
- **Vocabolario chiave:** `mohandes`, `mohandes-e barq`, `mohandes-e mohit-e zist`, `Farānse`, `khaste`, `chon`, `yekshanbe`, `qadimi`, `māshin`, `mobl`, `takht`, `khāne/xune`, `no/jadid`, `laptāp`, `kuchak/kuchik/kuchulu`, `bozorg`, `fil`, `javān`, `dokhtar`, `pesar`, `pir`, `bābābozorg`, `māmānbozorg`, `khoshmaze`, `bādemjān/bādemjun`, `badmaze`, `limu`, `bāmaze`, `ghazā`, `doost-dokhtar`, `ghashang`, `sholugh`, `gol`, `masalan`, `ruz-e khubi dāshte bāshid`.
- **Cultura:** `bābābozorg/māmānbozorg` sono forme familiari: aggiungere formali `pedarbozorg/mādarbozorg`. Famiglia allargata è tema culturale forte: da espandere.
- **Errori / innaturale:**
  - `esm-e man Fabio ast (colloq. …e)` incompleto: parlato `esm-am Fabio-e`. `u mohandes ast` → `u mohandese`.
  - `man khasteam chon ziyād kār kardam`: ok ma `khaste-am` con trattino; è l'unico passato di `kār kardan` senza paradigma.
  - `pesar-e man kuchak ast`: ambiguo (piccolo di statura/età) → `pesar-am kuchike`. `kuchulu` non è “piccolo” neutro: è diminutivo affettivo.
  - `limu badmaze ast` “il limone è cattivo (di sapore)”: un limone è `torsh` acido (parola che arriva solo in L5). `badmaze` è un giudizio negativo forte.
  - `bāmaze` = divertente/simpatico ma anche “saporito”: il gioco con `khoshmaze` va spiegato o crea confusione.
  - `in khiābān sholugh ast`: `khiābān` strada non è nella tabella; `sholugh` = affollato/rumoroso, ok.
  - `masalan, in faqat yek mesāl ast`: frase tautologica da manuale, scartare. `yek` articolo indeterminativo mai spiegato.
  - `ruz-e khubi dāshte bāshid`: congiuntivo di cortesia mai spiegato; tenere come formula fissa con coppia `bāshi` L7.
- **Riuso app:** professioni (tagliare `mohandes-e mohit-e zist`, troppo specifico), casa/aggettivi con coppia `qadimi/pir`, famiglia. Scartare `fil`, `laptāp`, esempio `masalan`.

### L3 (27/11/2025) — Mangiare, pasti, luoghi, frequenza, meteo

- **Tema:** verbo `xordan` (passato/presente/negativo 1ª pers.), pasti, cibi/bevande, `dar/bā`, colleghi/frequenza, meteo.
- **Grammatica:** primo paradigma (parziale) presente/passato, avverbi `ma'mūlan/gāhi/hargez/aslan`, meteo colloquiale in `-e`.
- **Vocabolario chiave:** `xordan/xordam/mixoram/nemixoram`, `sobhāne`, `nāhār`, `shām`, `asr`, `shir`, `qahve`, `nān/nun`, `toxm-e morgh`, `māst`, `panir`, `kare`, `sup`, `qazā`, `dar`, `bā`, `emshab`, `hamkār`, `ma'mūlan`, `gāhi`, `hargez`, `aslan`, `havā chetore?`, `āftābiye/abriye/bāruniye/barfiye/khube/tufāniye`, `bād dārad`, `fardā`, `sarde/garme`, `Tehrān/Rom`.
- **Cultura:** colazione persiana (`nān`, `panir`, chāy) è un ottimo aggancio; `asr` è il tardo pomeriggio del tè. Contrasto Tehrān/Rom sul meteo: tenere, è personale e memorabile.
- **Errori / innaturale:**
  - `asr` glossato “afternoon (snack time)”: sbagliato, `asr` = tardo pomeriggio/prima serata; lo snack è `asrāne`.
  - `man sobhāne nān xordam` telegrafico → `barāye sobhāne nān khordam` o `sobhāne khordam`. Idem `emshab shām sup mixoram`.
  - `qahve/shir mixoram` “mangio caffè/latte”: nel parlato `khordan` si usa anche per bere (specie chāy), ma in L6/L8 compare `minusham` senza mai contrastare i due. Da spiegare: `nushidan` bere (neutro), `khordan` mangiare e, colloquialmente, bere tè/caffè.
  - `man dar xāne hastam` → parlato `tu khune-am`. `bā hamkār` senza possessivo vs `bā hamkāram` L8: incoerente.
  - `u aslan qahve nemixore`: salto di registro e di persona (`nemixore` colloquiale 3ª) senza avviso.
  - Meteo, errore grammaticale vero: `havā abri va sarde ast` e `havā barfi va kheyli sarde ast` — `sarde` contiene già `-e` (= è), `ast` è di troppo/sbagliato → `havā abri va sarde`. Idem coerenza: o tutto colloquiale `-e` o tutto formale `ast`.
  - `havā bād dārad` formale/libresco → `bād miād` / `havā bādiye`. `fardā havā bāruni nist` → `fardā bārun nemiād`.
  - `qazā` vs `ghazā` L2; `xordan/mixoram` con `x` contro `kh` altrove.
- **Riuso app:** due nodi forti: “A tavola” (pasti+cibi+`mixoram`) e “Che tempo fa?” (meteo colloquiale, corretto). Frequenza (`ma'mūlan/gāhi/hargez`) da riciclare in ogni nodo-routine.

### L4 (04/12/2025) — Andare, luoghi, perché, casa/pulizia, sazietà

- **Tema:** `raftan` passato/presente, luoghi/compagnia/modo, `cherā?/chon`, stanze/pulizia, cibo/sazietà.
- **Grammatica:** `be … raftam/miravam`, negativi `naraftam/nemiravam`, domande `cherā … miravi/narafti?`
- **Vocabolario chiave:** `raftan/raftam/naraftam/miravam (miram)/nemiravam (nemiram)`, `sar-e kār`, `kelās`, `bāshgāh`, `resturān`, `Irān`, `Pāris`, `Yunān`, `mehmāni`, `piyāde`, `dust-dokhtar`, `dustam`, `cherā?`, `varzesh kardan`, `dočarxe`, `xāne`, `āshpazxāne`, `hammām`, `otāq/otāgh`, `tamiz`, `kasif`, `barf`, `dast`, `bastani`, `sir`, `hichi`, `parvāne`.
- **Cultura:** `mehmāni` (festa/ospitalità) è parola-chiave persiana: da sviluppare con ta'ārof e inviti. `sar-e kār` idiom “al lavoro”.
- **Errori / innaturale:**
  - `man be sar-e kār raftam` → più naturale `raftam sar-e kār`; e in L8 diventa `be kār miravam`: le due forme vanno riconciliate (`sar-e kār` = sul posto di lavoro; `be kār` più formale/generico).
  - `man hanuz be Irān naraftam` ok, ma `hanuz … naraftam` “non sono ancora andato” è una struttura da spiegare, non da dare per scontata.
  - `man sā'at hasht be kelās raftam`: manca ezafe → `sā'at-e hasht`.
  - `be bāshgāh miravam chon bā dočarxe varzesh mikonam` “vado in palestra perché faccio sport con la bici”: innaturale/logica traballante → `docharkhe-savāri mikonam` vado in bici; `bā docharkhe miram` ci vado in bici.
  - `xāne gāhi tamiz nist chon man khaste hastam` → parlato `gāhi khune tamiz nist, chon khaste-am`.
  - `dastam kasif ast` → `dast-am kasife` (e “mani” = `dast-hām`).
  - `man sir hastam` → `siram`. `hichi nemixoram` doppia negazione da spiegare.
  - `dočarxe` con `č` contro `docharxe` L8; `otāq/otāgh` doppia forma.
- **Riuso app:** nodo “Vado…” (luoghi + `miram/raftam` + `piyāde/bā otobus`) e mini-nodo casa `tamiz/kasif`. Scartare `parvāne`, `barf sefid ast` (banale, già colori).

### L5 (08/12/2025) — Avere, dolori, passato di avere/essere, gusti

- **Tema:** `dāram/nadāram`, `hichi`, dolori composti, `dāshtan→dāshtam`, `budan→budam`, gusti e snack.
- **Grammatica:** avere presente/passato 1ª pers., essere passato, aggettivi di gusto predicativi.
- **Vocabolario chiave:** `xāhar`, `māshin`, `medād`, `livān`, `jāmedādi`, `sar-dard`, `zānu-dard`, `del-dard`, `dandān-dard`, `dāshtan/dāshtam`, `goldān`, `sā'at`, `ghārch`, `budan/budam`, `teshne`, `bache`, `mive`, `shirin`, `torsh`, `talx`, `shur`, `malas`, `tond`, `xoshk`, `dāru`, `ājil`, `bādam`, `anār`.
- **Cultura:** `ājil` e `anār` = Yaldā/Nowruz: aggancio da usare. `malas` agrodolce è concetto molto persiano (cucina dolce-acida): da valorizzare.
- **Errori / innaturale:**
  - `man xāhar dāram` → `yek xāhar dāram` “ho una sorella” (serve `yek`).
  - `man ghārch dāshtam` “avevo funghi” senza contesto/quantità: esempio vuoto. Idem `medād/livān/jāmedādi dāram`: oggetti scolastici a bassa priorità.
  - Dolori: pattern ottimo `-dard dāram`, ma `dandān-dard` formale vs parlato `dandun-dard`; manca `saram dard mikone` “mi fa male la testa”, forma altrettanto comune.
  - `sā'at` = orologio/orario/ora: polisemia mai segnalata (poi L6 `sā'at chand ast?`, L8 orari).
  - `bache shirin ast` “il bambino è dolce”: per “carino” si dice `bāmaze`/`dus-dāshtani`; `shirin` va bene per `mive`.
  - `man kami malas dust dāram` → `ta'am-e malas-o kami dust dāram`: `malas` aggettivo usato come sostantivo.
  - `man qazā-ye tond dust nadāram` → con oggetto specifico `qazā-ye tond-o dust nadāram`.
  - `ājil xoshk ast` “la frutta secca è secca”: tautologia, scartare come esempio.
  - `sosis-e xuk` vedi sopra: non è modello culturale.
- **Riuso app:** nodo “Mi fa male…” (dolori, utilissimo in viaggio) e nodo gusti (`shirin/torsh/talx/shur/malas/tond`) con degustazione interattiva. Scartare oggetti scolastici e `ghārch/goldān`.

### L6 (11/12/2025) — Passato, geografia, età/numeri, frequenza/quantità

- **Tema:** `kār kardam`, `māhi xordam`, `chi xordi?`, città/paese/mare + `be`, età e numeri, `har sāl/gāh-be-gāh/kam`, aggettivi.
- **Grammatica:** domande con `chand`, età con `sāl dāram`, ora con `sā'at chand ast?`
- **Vocabolario chiave:** `kār kardan/kardam`, `māhi`, `chi?/che?`, `shahr`, `keshvar`, `daryā`, `be`, `chand`, `chand sālete?/chand sāl dāri?/chand sālat ast?`, `bist-o-shesh` 26, `si-o-se` 33, `chehel` 40, `shast-o-yek` 61, `haftād` 70, `Sārā chand sāl dārad?`, `sā'at chand ast?`, `har sāl`, `gāh-be-gāh`, `gāhi`, `kam`, `javān`, `bāhush`, `charb`.
- **Cultura:** nessuna; `Sārā` nome persiano comune, ok per personaggi dell'app.
- **Errori / innaturale:**
  - Numeri a macchia di leopardo: senza 1–20 non si dicono ore, prezzi, età sotto i 20. Da rifare come sistema (1–10, decine, `o` di collegamento).
  - `sā'at chand ast?` formale → parlato `sā'at chande?` Risposta all'età `man bist-o-shesh sāl dāram` neutra; parlato anche `bist-o-shesh sāl-ame`.
  - `in keshvar zibāst`: contrazione `zibā+ast` mai spiegata (parlato `zibāst` va benissimo, ma va detto).
  - `man be daryā miravam` → parlato `miram daryā`. `man har sāl be Irān miravam` affermazione personale non vera/modello fuorviante.
  - `gāh-be-gāh` è formale/letterario rispetto a `gāhi`: etichettare.
  - `man kam shirin dust dāram` stesso problema di L1/L5 → `shirini-ro kam dust dāram`.
  - `che xordi?` presentato alla pari di `chi xordi?`: nel parlato domina `chi xordi?`.
- **Riuso app:** nodo età/numeri (rifatto sistematico) e `chi xordi? — māhi khordam` come dialogo-Stories. Tripletta età = quiz registro perfetto.

### L7 (14/12/2025) — Pulire la casa, shopping, preferenze con `chon`, salute

- **Tema:** `tamiz kardan` + `rā`, `xaridan` + `az/barāye/chon`, cose da comprare, preferenze/motivi, dolori/stanchezza, formule di augurio.
- **Grammatica:** prima introduzione di `rā`, `dust dāshtan` presente/passato, `niyāz dāram`.
- **Vocabolario chiave:** `tamiz kardan/mikonam`, `xāne/xune`, `rā`, `āxar-e hafte`, `xaridan/xaridam/mixaram/nemixaram`, `az`, `barāye`, `chon`, `forushgāh`, `supermārket`, `soqāti`, `halqe`, `gol-e ghermez`, `bādām-e zamini`, `āb`, `filter`, `benzin`, `kashk`, `fenjān`, `ketāb`, `dust dāshtan/dāram/nadāram`, `bāhāl`, `mofid`, `kesel-konande`, `xatarnāk`, `mariz`, `arzān`, `gerān`, `varzesh`, `safar`, `gardesh`, `kelās-e fārsi`, `niyāz dāram`, `dast-dard`, `kamar-dard`, `ruz-e xubi dāshte bāshi`.
- **Cultura:** `soqāti` souvenir/regalo da viaggio è concetto culturale centrale (si torna sempre con soqāti): da sviluppare. `kashk` andava spiegato (latticino fermentato, āsh-e reshte) o tolto. `bāhāl` slang giovanile: etichettare registro.
- **Errori / innaturale:**
  - `rā` insegnato solo in forma formale e solo con `xāne rā`: manca `-ro/-o` parlato e manca il contrasto definito/indefinito (vedi §3).
  - Template rotti: `man … dust dāshtam va xaridam`, `man barāye … … xaridam`, `chon dust dāram`, `chon niyāz dāram` (vedi §3 per correzioni).
  - `man be safar miravam chon dust dāram` → `miram safar, chon safar-o dust dāram`. `be safar raftan` è formale.
  - `kelās-e fārsi/varzesh/Formul 1 dust dāram/nadāram` senza `-ro` (vedi §3).
  - `arzān` mai usato in esempio; `xatarnāk/mariz` elencati e mai usati: vocabolario morto.
  - `niyāz dāram` formale; parlato `lāzem dāram`.
  - `man khaste hastam, emruz xāne rā tamiz nemikonam` → parlato `khaste-am, emruz khune-ro tamiz nemikonam`.
- **Riuso app:** nodo shopping (`az forushgāh … kharidam`, `barāye … kharidam`, `arzān/gerān` + prezzi da aggiungere: `chand-e?` manca!) e nodo preferenze+`chon`. Scartare `filter/benzin/kashk` senza contesto.

### L8 (20/12/2025) — Regali, orari/routine, lavarsi, frequenza, trasporti

- **Tema:** `kādo dād`, svegliarsi/orari, `mishuram` + `rā`, doccia/denti, `ruzi … bār`, andare/trasporti/tempo libero, routine pasti/cucina/sonno, `vaqti`.
- **Grammatica:** orari con `sā'at-e … o nim/daqiqe`, frequenza, subordinate con `vaqti`, coppia `misham/mishavam`, `nemidānam/nemidunam`.
- **Vocabolario chiave:** `kādo`, `dād`, `modiram`, `panetone`, `sā'at`, `fardā`, `āxar-e hafte`, `har ruz`, `sobh`, `bidār misham/mishavam`, `daqiqe`, `o nim`, `shostan/mishuram`, `rā`, `dast/dastam`, `livān`, `lebās`, `zamin`, `surat/suratam`, `dush migiram/gereftam`, `mesvāk mizanam`, `har shab`, `ruzi yek/do bār`, `chand bār?`, `minushi?/mizani?/mixori?`, `chāy`, `hichi`, `yā`, `pārk`, `piyāde-ravi`, `otobus`, `docharxe`, `be kār miravam/nemiravam`, `mipazam`, `vaqti`, `mixābam`, `nemidunam`.
- **Cultura:** `panetone` come kādo del capo: aneddoto personale carino, riusabile come Story natalizia; aggiungere `hedye` formale e usanza dei regali. Chāy 3–4 volte al giorno: cultura del tè da esplicitare.
- **Errori / innaturale:**
  - `modiram be man panetone kādo dād`: ordine marcato → `modir-am be man panetone kādo dād` ok ma più naturale `modir-am barā-m panetone kādo āvord` / `be man kādo dād`. Almeno etichettare `kādo` colloquiale.
  - Orari: `sā'at-e shesh o panjāh daqiqe` iper-preciso → `sā'at-e shesh-o-panjāh`; `shesh o si daqiqe` vs `shesh o nim` entrambi dati, bene, ma va detto che `o nim` è la forma parlata normale.
  - `man dastam rā mishuram` “mi lavo le mani”: singolare + `rā` formale → parlato `dast-hām-o mishuram`. `lebās rā mishuram` → `lebās-hā-ro mishuram`. `zamin rā mishuram` “lavo il pavimento”: si dice `kaf-o mishuram` o `zamin-o ti mikasham` (passo lo straccio).
  - Tema presente `shur-` da `shostan` (parlato `shustan`) mai segnalato come irregolare.
  - `man ruzi hichi yā yek chāy minusham` innaturale → `ruzi yek fenjān chāy minusham, yā hichi`. Manca `fenjān` qui (c'era in L7).
  - `man ruzi yek bār be kelās-e fārsi miravam`: frequenza irrealistica come modello; `be kār miravam` vs `sar-e kār` L4 da riconciliare.
  - `vaqti khoshhāl hastam, bastani mixoram` → `vaqti khoshhālam…`. `vaqti` + presente è struttura avanzata data senza spiegazione: nell'app rimandare o dare come formula.
- **Riuso app:** **la migliore**: nodo “La mia giornata” (orari + `bidār misham`, `dush migiram`, `mesvāk mizanam`, `sobhāne mixoram`, `shām mipazam`, `mixābam`, `ruzi … bār`) è già un percorso Duolingo. Dialoghi domanda/risposta `to ruzi chand bār …?` pronti per Stories.

### L9 (28/12/2025) — Revisione: celebrare, vedere, casa, aggettivi del corpo

- **Tema:** `jashn gereftan`, `didan` + `rā`, `asr`, oggetti di casa + `tamiz/kasif` + `vali`, aggettivi altezza/corpo/peso/aspetto.
- **Grammatica:** oggetto definito con `rā`, plurale `-hā` (silenzioso), contrasto con `vali`.
- **Vocabolario chiave:** `jashn/jashn gereftan/migiram/gereftam`, `tavalodam`, `sāl-e no`, `didan/mibinam/didam`, `asr`, `miz`, `boshqāb/boshqābhā`, `zarf/zarfhā`, `qāshoq`, `farsh`, `hammām`, `tamiz`, `kasif`, `vali`, `boland`, `kutāh`, `chāq`, `ezāfe vazn dāram`, `lāghar`, `sangin`, `sabok`, `zesht`.
- **Cultura:** `jashn`, `sāl-e no`, `farsh`: Nowruz e tappeto persiano sono a portata di mano e non vengono nominati. Da costruire: nodo Nowruz (haft-sin, `sāl-e no mobārak` — formula mai insegnata!).
- **Errori / innaturale:**
  - `tavalodam rā / sāl-e no rā jashn migiram` → parlato `tavalodam-o / sāl-e no-ro jashn migiram`.
  - `man modir rā mibinam` → `modir-o mibinam` / `modir-am-o mibinam` se è il mio capo.
  - `in kif sangin ast vali in kif sabok ast`: stesso dimostrativo per due borse → `in kif sangine, un yeki saboke`.
  - `boland/kutāh` valgono per altezza e lunghezza: da segnalare. `lāghar/zesht/chāq`: registro potenzialmente offensivo; nota su `chāq` presente e buona, estenderla.
  - Lezione di “revisione” ma introduce molto lessico nuovo senza riciclo sistematico: nell'app la revisione va fatta con esercizi misti, non nuove tabelle.
- **Riuso app:** nodo celebrazioni (`jashn migiram`, compleanno, Nowruz) e aggettivi opposti con `vali`. Oggetti di casa: selezionare `miz/boshqāb/qāshoq/farsh`, scartare doppioni `zarf/zarfhā`.

### L10 (06/01/2026) — Vacanze, scala dei gusti, insetti, telefonare, `khosh-`

- **Tema:** viaggio/vacanze/riposo, dire mi piace/odio/adoro, insetti/serpente, `tamās gereftan`, composti con `xoš-`.
- **Grammatica:** costruzioni con `az … xošam/badam mi-āyad`, `be … alāqe dāram`, `āšeq-e … hastam`, `az … motanafferam`, `az … mitarsam` (solo in esempio).
- **Vocabolario chiave:** `safar`, `dar tul-e safar`, `ta'tilāt`, `esterāhat kardan/kardam/mikonam`, `āteš-bāzi`, `bāzi`, `xarid/xarid kardan`, `gardesh`, `āšeq-e … hastam`, `alāqe dāram`, `xošam mi-āyad`, `badam mi-āyad`, `motanafferam`, `man ham hamintor`, `hašare/hašare-hā/hašarāt`, `mār`, `mitarsam`, `tamās gereftan/migiram/gereftam`, `mādar`, `tamās dāram`, `xošbu`, `atr`, `xoš-chehre`, `xoš-šāns`, `xoš-baxt`, `fekr mikonam`.
- **Cultura:** `āteš-bāzi` richiama Chahārshanbe Suri/Nowruz e Capodanno: da collegare. `xoš-` come prefisso positivo è una bella finestra sulla morfologia persiana.
- **Errori / innaturale:**
  - `man ta'tilāt esterāhat mikonam` manca preposizione → `dar ta'tilāt…` / parlato `tu ta'tilāt esterāhat mikonam`. `be gardesh miravam` → `miram gardesh`.
  - Forme formali presentate come neutre: `xošam mi-āyad` → parlato `khosh-am miād`; `badam mi-āyad` → `bad-am miād`; `āšeq-e safar hastam` → `āšeq-e safaram` (e `āšeq` è forte: innamorato/fanatico, da dosare).
  - `motanafferam` etichettato “colloq.”: è piuttosto formale/neutro; parlato `az-esh motenafferam` resta forte, più comune `bad-am miād`.
  - `az hašarāt badam mi-āyad`: plurale formale + verbo formale in frase da conversazione → `az hashare-hā bad-am miād`.
  - Telefonare: `bā mādaram tamās gereftam` formale; parlato quotidiano `be māmān-am zang zadam` — **mai insegnato**, ed è la forma da dare per prima. Preposizione che cambia (`bā … tamās gereftan` vs `emruz be dustam tamās migiram`) senza spiegazione.
  - `alān tamās dāram` “sono in chiamata” dubbioso → `dāram sohbat mikonam` / `sar-e tamās-am`.
  - `man atr dust dāram` senza `-ro`; `fekr mikonam xoš-šāns hastam` → `fekr mikonam khosh-shānsam`.
  - Traslitterazione: `āteš/xoš/hašare` con `š` contro `sh` ovunque altrove.
- **Riuso app:** nodo “Adoro / odio” con scala dei gusti (perfetto per quiz graduati e spiegazioni A/B/C) e nodo vacanze. Telefonare rifatto con `zang zadan`.

### L11 (11/01/2026) — Presente progressivo `dāram …`

- **Tema:** luogo/tempo, `dāri chi-kār mikoni?`, progressivo con imparare/esercitarsi/sport/cibo/pulizie/lavoro, lingua, preparazione/aiuto, dottore/matrimonio/futuro, guidare/riparare/prenotare.
- **Grammatica:** `dāram/dāri + presente` progressivo, `xodam rā … āmāde kardan`, `be … komak kardan`, `be … fekr kardan`.
- **Vocabolario chiave:** `birun`, `alān`, `madrese`, `dāri chi-kār mikoni?`, `dāram … yād migiram`, `tamrin kardan`, `varzesh kardan`, `qazā`, `mive`, `mixaram`, `pāstā`, `mipazam`, `omlet`, `bishtar`, `dorost kardan`, `nāhār`, `rā`, `tamiz kardan/kardam`, `sābun`, `bānk`, `zabān-e fārsi`, `hamini ke hast`, `xodam`, `āmāde kardan`, `mosāhebe-ye kāri`, `erā'e`, `e'terāz`, `tazāhorāt`, `komak kardan`, `doktor`, `mo'āyene kardan/mikonad`, `ezdevāj`, `āyande`, `fekr mikonam`, `rānandegi kardan`, `televizion`, `ta'mir kardan`, `rezerv kardan`, `belit`.
- **Cultura:** nessuna; `hamini ke hast` è l'unico idiom. Occasione persa: `yād gereftan-e zabān-e fārsi` poteva aprire una nota su persiano/fārsi/dari.
- **Errori / innaturale:**
  - Progressivo sovraesteso come se fosse l'unico presente: in persiano `mixoram/mipazam` copre già “sto mangiando/cucinando”; `dāram …` aggiunge enfasi “proprio adesso”. Da insegnare il contrasto, altrimenti l'allievo dice `dāram` ovunque.
  - `dāram alān varzesh mikonam` ordine → `alān dāram varzesh mikonam`.
  - `man omlet rā bishtar dust dāram`: comparativo senza termine di paragone → `omlet-o bishtar az … dust dāram`; parlato `-ro`.
  - `man xāne tamiz kardam` senza `rā` contro `dāram xāne rā tamiz mikonam` stessa lezione (vedi §3).
  - `dāram dar bānk kār mikonam` → parlato `tu bānk kār mikonam` (e non è progressivo necessario: è il lavoro abituale).
  - `doktor fardā man rā mo'āyene mikonad` formale → parlato `doktor fardā man-o mo'āyene mikone`; lettura futura con `fardā` da segnalare.
  - `dāram resturān rezerv mikonam` “prenoto il ristorante” → `dāram yek miz tu resturān rezerv mikonam` (si prenota un tavolo).
  - `belit` scritto بلیط/بلیت: doppia grafia da fissare (`belit`).
  - Lessico fuori livello: `mosāhebe/erā'e/e'terāz/tazāhorāt/ezdevāj/mo'āyene/ta'mir/rānandegi` in una lezione sotto A2.
- **Riuso app:** nodo “Cosa stai facendo?” (`dāri chi-kār mikoni? — dāram fārsi yād migiram/tamrin mikonam/pāstā mipazam`) con dialoghi Stories. Scartare/rimandare sezioni 7–9 quasi intere.

---

## Mappa di integrazione consigliata (path Duolingo)

Ordine diverso dalla fonte: prima sopravvivenza e parlato, grammatica a piccole dosi dentro i nodi, ogni nodo = una lezione mista (ascolto/scelta/riordino/produzione) + mini-dialogo Stories. Default colloquiale, toggle formale sempre disponibile.

| Nodo | Contenuto | Da quali lezioni | Da aggiungere (manca nella fonte) |
|---|---|---|---|
| 1. Ciao, sono… | `salām`, `esm-am …-e`, `ahl-e Itāliyā-am`, `hālet chetore?/khubam`, `merci`, `khodāfez` | L1–L2 | saluti, `shomā`, `bale/na`, `bebakhshid` |
| 2. Colori e gusti | colori 5+5, `che rangi dust dāri?`, `…-ro dust dāram/nadāram` | L1, L7 | `-ro` parlato, regola generico/definito |
| 3. A tavola | pasti, cibi, `mixoram/minusham`, gusti `shirin/torsh/…/malas` | L3, L5 | colazione persiana, chāy, `lotfan` al ristorante |
| 4. Che tempo fa? | `havā chetore?`, `āftābiye/abriye/bāruniye/sarde/garme` | L3 | correzione `sarde ast`; stagioni |
| 5. La mia giornata | orari, `bidār misham`, `dush migiram`, `mesvāk mizanam`, `ruzi … bār`, `mixābam` | L8 (+L6 numeri) | numeri 1–20 sistematici, giorni settimana |
| 6. Casa mia | stanze, `tamiz/kasif`, `khune-ro tamiz mikonam`, famiglia | L2, L4, L7, L9 | possessivi `-am/-et/-esh`, plurale `-hā` |
| 7. Vado… | `miram/raftam`, luoghi, `piyāde/bā otobus`, `cherā?/chon` | L4, L8 | `kojā?` dove, direzioni base |
| 8. Shopping | `mixaram/kharidam`, `az/barāye`, `arzān/gerān`, `soqāti` | L7 | `chand-e?` quanto costa, prezzi, bāzār, ta'ārof al negozio |
| 9. Mi fa male / sto… | dolori `-dard dāram`, `khaste-am`, `teshne-am`, `siram`, emozioni | L1, L5, L7 | `saram dard mikone`, farmacia |
| 10. Cosa stai facendo? | `dāri chi-kār mikoni?`, `dāram fārsi yād migiram`, telefonare `zang mizanam` | L11, L10 | contrasto presente/progressivo |
| 11. Adoro / odio | scala gusti L10, `chon`, `vali`, `man ham hamintor` | L7, L9, L10 | dosaggio di `āšeq` |
| 12. Feste e vacanze | `jashn migiram`, `tavalod`, Nowruz, `safar/ta'tilāt/esterāhat`, `kādo` | L8, L9, L10 | Nowruz/haft-sin, Yaldā, auguri `mobārak` |

**Regole di import (checklist prima di mettere qualsiasi frase in app)**

1. Traslitterazione normalizzata: `kh` (mai `x`), `gh` per غ/ق, `sh/ch` (mai `š/č`), `dust` (mai `doost`), ā/ī/ū coerenti, ezafe con trattino (`esm-e`, `ahl-e`, `sā'at-e`).
2. Significato in **italiano**; via colonna pronuncia inglese; audio nativo come riferimento, voci maschile/femminile coerenti col personaggio.
3. Ogni frase etichettata: **parlato** (default) e, dove esiste, **formale**. Mai `hastam/ast/miravam/rā/dar` presentati come parlato.
4. Oggetto definito → `-ro/-o` parlato (`khune-ro`, `ketāb-o`), `rā` solo in variante formale; oggetto generico/indefinito → niente marcatore, con spiegazione nei quiz A/B/C.
5. Paradigmi minimi espliciti quando un verbo entra: tema presente + 1ª/2ª/3ª singolare (`miram/miri/mire`), passato 1ª (`raftam`); verbi composti marcati.
6. Frasi personali neutralizzate o rese scelta dell'utente (nome, città, professione, età); niente affermazioni false come modello.
7. Cultura persiana aggiunta dove la fonte tace: saluti/ta'ārof, chāy/ospitalità, Nowruz/Yaldā, bāzār/soqāti, cucina (`malas`, `ājil`, `anār`, `farsh`).
8. Scartati in partenza: glosse EN, pronuncia inglese, tabelle-blocco, nomi casuali (`parvāne/fil/qārch/jāmedādi/filter/benzin`), astratti L11 (`e'terāz/tazāhorāt/erā'e/mosāhebe/ezdevāj/mo'āyene`), esempi tautologici (`ājil xoshk ast`, `masalan…`), `sosis-e xuk` come modello.

## Nota finale

Le lezioni sono appunti di un percorso reale, non un corso: il loro valore è il vocabolario vissuto e le coppie di registro colte dal vivo. L'integrazione giusta non è trascrivere le tabelle, ma estrarre temi, cornici e coppie colloquiale/formale, correggere gli errori elencati sopra e ricostruire ogni nodo come lezione mista con audio nativo e spiegazioni di registro. Fatto questo, L1–L11 coprono bene i primi ~12 nodi sotto A2; restano da scrivere da zero saluti/cortesia, numeri sistematici, prezzi, direzioni e cultura (Nowruz/ta'ārof), che nella fonte mancano quasi del tutto.
