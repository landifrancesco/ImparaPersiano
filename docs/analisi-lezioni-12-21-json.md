# Analisi lezioni 12–21 + backup JSON — integrazione in ImparaPersiano

> Fonti lette integralmente: `/tmp/farsi-lessons-txt/Lezione_12…21_*.txt` (18/01–10/05/2026)
> e `~/workspace/farsi-lessons-source/Farsi/elham_farsi_backup_2026-05-10.json`
> (24 lezioni, 1129 voci). Materiale in parte processato con AI: **non importare alla cieca**.
> Questo documento non modifica il codice dell'app; è la base curata per l'importazione.
>
> Convenzione adottata qui (consigliata per l'app, vedi §5.1): Finglish parlato teheranese
> con `kh gh sh ch zh`, vocale lunga `ā`, script persiano solo come supporto/TTS.
> Le glosse sono in italiano: il JSON ha solo inglese, e tradurre dall'inglese senza
> controllo ha già prodotto errori (vedi §4).

## 0. Sintesi in 10 righe

1. Le lezioni 12–21 hanno un arco didattico reale e buono: progressivo presente (12) →
   orari/routine e passato di «essere» (13) → posizioni in casa (14–15) → Nowruz e
   `khordan` al passato (16) → `mikhām/bāyad` + congiuntivo (17–19) → `bāyad/nabāyad`
   + `chon` sistematizzati (20–21). È materiale da livello A1→A2 parlato.
2. Le lezioni 12–19 sono appunti riorganizzati in registro **formale/scritto**
   (`mixāham, miravam, khāne, rā, ast`) con inserti colloquiali non etichettati.
   Le lezioni 20–21 sono riscritture espanse in inglese, molto migliori: dialoghi,
   pattern, note culturali, sezione correzioni.
3. Il JSON fa l'operazione opposta e preziosa: converte quasi tutto in **parlato
   teheranese** (`mikhām, miram, khune, ro, -e`). È la sua qualità principale per
   l'obiettivo dell'utente (parlato in Finglish), ma è incoerente nei dettagli.
4. **Non importare 1129 voci.** Solo 787 forme persiane distinte; 342 righe (30%)
   sono duplicati; 124 forme hanno traslitterazione o glossa divergente tra lezioni.
5. Errori veri ci sono e vanno corretti prima dell'importazione (§3): accordo
   soggetto-verbo (L18), `jā` per `kojā` (L13), `baste` = «scatola» (L14–15),
   `nabāyad` = «non devo / non ho bisogno» (L21), script urdu ھ in 29 voci JSON
   della Lesson 18, note AI senza senso in diverse voci JSON.
6. La cultura persiana è presente ma sottile: Nowruz senza Haft-Sin, ospitalità
   senza `ta'ārof`, `kabāb/nān/bāzār` solo in L20. Va aggiunta, non solo importata (§6.3).
7. Shortlist consigliata: **~130 voci/chunk in 12 nodi tematici** (§6), ognuno con
   coppia colloquiale/formale (§7), esempio e quiz «perché A/B/C si può dire».

---

## 1. Lezioni 12–21, una per una

### Lezione 12 — 18/01/2026 · Presente progressivo `dāram … mikonam`
- **Tema/grammatica:** progressivo con `dāram/dāri` («sto facendo»), domande
  `dāri chi-kār mikoni?` (inf.) vs `che kār mikonid?` (formale) — prima coppia di
  registro esplicita, ottima. Oggetto con `rā`, ezafe (`kafsh-e sefid`), `chon`.
- **Vocabolario:** casa/pulizie (`morattab kardan, jāru kardan, otāq, hayāt`),
  routine (`mu, shune kardan, bidār kardan`), verbi utili (`tashviq, moqāyese,
  entekhāb kardan`), lettura (`ketāb, maqāle, mo'allem, doktorā`), comunicazione
  (`tamās gereftan, khānevāde, musiqi/āhang gush dādan`), abbigliamento
  (`dastkesh, lebās-e varzeshi, pushidan`), aggettivi in `khosh-`
  (`khosh-heykal, khosh-raftār, khoshgel, khosh-akhlāq, khosh-ru`).
- **Cultura:** quasi assente; `hayāt` (cortile) e i complimenti `khosh-` sono
  spunti persiani reali da sviluppare (complimento alla persona, non solo aggettivo).
- **Valore per l'app:** alto. Il chunk `dāram … mikonam` + `dāri chi-kār mikoni?`
  è perfetto per un nodo Duolingo e per un dialogo Stories («Che stai facendo?»).
  Nel JSON diventa correttamente parlato: `dāram khune ro morattab mikonam`,
  `dāram muhāmo shune mikonam`, `dāram be khunevādam zang mizanam`
  (nota: `zang zadan` sostituisce `tamās gereftan`, più colloquiale e giusto).

### Lezione 13 — 08/02/2026 · Orari, routine, passato di «essere», speranze
- **Tema/grammatica:** `sā'at chande? / sā'at-e …`, routine (`bidār misham,
  miram sare kār, miram khune`), passato `budam/budi` + `hafte-ye pish, māh-e pish`,
  `omidvāram … konam` (congiuntivo introdotto senza nominarlo), `hamrāhi kardan … tā`,
  shopping (`kojā lebās mikhari? az forushgāh mikharam`).
- **Vocabolario:** `key? kojā? chand sā'at? berim ba'di` (frase da classe, utilissima),
  numeri in contesto (`noh, shish, haft o nim`), `piyāde-ravi, istgāh-e otobus, dāneshju`.
- **Cultura:** `saram sholuq bud` («avevo la testa affollata» = ero impegnatissimo)
  compare solo in un esempio: è un idiom da promuovere a voce autonoma.
  `ezdevāj kardan` senza contesto sociale: da trattare con leggerezza.
- **Valore:** alto per routine/orari; debole sui giorni della settimana (solo
  `doshanbe` = lunedì: il set va completato o rimandato a un nodo dedicato,
  ricordando che in Iran la settimana inizia sabato, `shanbe`).

### Lezione 14 — 15/02/2026 · `anjām dādan`, posizioni, casa, trasporti
- **Tema/grammatica:** `kārhāmo anjām dādam/midam` (con nota colloquiale `midam`,
  corretta), passato `raftam/rafti` con `bā dustam be sinamā`, preposizioni di
  posizione con ezafe (`ru-ye, zir-e, kenār-e, beyn-e, dar`), `az/be/barāye`,
  `ham` (anche).
- **Vocabolario:** stanze/oggetti (`yakhchāl, tup, kif, kule-poshti, boshqāb,
  kābinet, komod, takht, otāq-e khāb, miz, laptop, mobl, sandali, livān`),
  `zirzamin, gard o khāk`, trasporti (`qatār, havāpeymā`), `kādu, forushande, maqāze`.
- **Cultura:** esempi personali veri (Padova→Venezia, Berlino in treno, Iran in aereo):
  da riusare nei dialoghi, sono la voce dell'utente, non frasi da manuale.
- **Valore:** medio-alto; il nodo «dove sta la cosa?» è molto quizabile con immagini.
  Ma vedi errore `baste` in §3.

### Lezione 15 — 09/03/2026 · Università, posizioni (ripasso), cucina al passato
- **Tema/grammatica:** luoghi di studio (`dāneshgāh, ketābkhune, sālon-e motāle'e`),
  `ehtemālan, qabl-e…`, ripasso posizioni + `posht-e, bālā-ye, kojāst?`, direzioni
  `chap/rāst`, passato culinario (`pokhtam, khordam, dorost kardam, dust dāshtam`),
  `ba'd-e / hengām-e` + `hichi nakhordi`.
- **Vocabolario:** animali/oggetti in lista scollegata (`sag, gorbe, khargush, arusak,
  goldān, kolāh, panjare, āyne, sink, parde, televizyon, bālesh, derakht`),
  ingredienti (`roghan, felfel-e qermez, sir, nārgil, keyk`), `chāy, moz, varzesh, dars`.
- **Cultura:** cucina come porta d'ingresso (olio, aglio, peperoncino) ma nessun piatto
  persiano nominato: occasione persa, da colmare con `kuku sabzi, ghormeh sabzi` ecc.
- **Valore:** medio. Metà è ripasso della L14; la lista animali/oggetti è la parte
  meno importabile così com'è (parole isolate, niente chunk). Buoni invece
  `hichi nakhordam` e la struttura `ba'd az / moghe-e` (forma JSON, migliore).

### Lezione 16 — 22/03/2026 · Nowruz, `khordan`, persone intorno a te
- **Tema/grammatica:** `āyā midāni?`, passato di `khordan` in paradigma completo
  (unica tabella di coniugazione delle 10 lezioni: da tenere come modello),
  `qabl/ba'd/pariruz`, aggettivi-opinione (`motefāvet, khaste-konande, tekrāri`),
  composti in `ham-` (`hamsāye, hamsar, hamkār, hamkelāsi` — morfologia trasparente,
  ottima per quiz «indovina dal pezzo»).
- **Vocabolario:** Nowruz e regali (`kādu gereftam/dādam, jurāb`), cibo (`nimru,
  shirini, ābjo, sharāb, qors`), `sar-o-sedā, boland`.
- **Cultura:** è LA lezione culturale eppure Nowruz resta una parola: niente
  `sāl-e no mobārak`, Haft-Sin, `eydi`, `sabzi polo bā māhi`, `sizdah bedar`.
  Da espandere in un nodo culturale vero (cultura persiana, non stato islamico,
  come richiesto dall'utente). `ābjo/sharāb`: nominare l'alcol senza nota sul
  contesto iraniano è incompleto in entrambe le direzioni.
- **Valore:** alto per `khordan` (= mangiare/bere/prendere una medicina: concetto
  chiave per un italiano) e per i composti `ham-`.

### Lezione 17 — 29/03/2026 · `mikhām/bāyad` + congiuntivo, gusti
- **Tema/grammatica:** svolta della serie: dopo `mikhām` e `bāyad` il verbo va al
  congiuntivo (`bokhoram, beram`). `estefāde kardan az…`, passato narrativo
  (`raftam, didam, bāzi kardim chon havā khub bud`), preferenze
  (`bishtar/kamtar dust dāram`, `mored-e alāqe`), domande sì/no con `āyā`,
  `vaqti ke…, vaqt nadāram, ki midune?`.
- **Vocabolario:** ristorante/ordine (`sefāresh dādan, supermārket, ākhar-e hafte`),
  cibi (`gusht, tut-farangi, peste, tond, pāstā, pitzā, sushi, kuku`).
- **Cultura:** `peste` (pistacchio) e `kuku` sono persiani veri ma restano etichette:
  `kuku sabzi` a Nowruz collegherebbe L16 e L17 in un filo culturale.
- **Valore:** molto alto: è il pattern più produttivo dell'A2 parlato.

### Lezione 18 — 03/04/2026 · Piani con `mikhām ke…`, lettura, weekend
- **Tema/grammatica:** estensione del congiuntivo a molti verbi (`benusham, bekharam,
  bedaham, bekhānam, tamiz konam`), `pish-e + persona` vs `be + luogo` (distinzione
  eccellente e molto persiana), `kheili vaghte … nakhordam` (chunk colloquiale vero),
  `vaqti … khāndam, mikhām … bekhānam`.
- **Vocabolario:** desideri alimentari (`tirāmisu, bastani, shir, āb, teshne`),
  regali (`gol, kādu`), viaggi (`safar, ta'tilāt, dar māh-e mey`), lettura
  (`romān, dāstān, kam romān mikhānam, vaqt dāram`), `shamshir, soqhāti`.
- **Cultura:** `soqhāti` (souvenir-regalo da viaggio) è un concetto culturale vero,
  relegato a un esempio bonus: da promuovere. Mesi gregoriani (`mey`) senza mesi
  persiani (`ordibehesht`…): per parlare con iraniani servono almeno i nomi di Nowruz.
- **Valore:** alto, ma con l'errore di accordo più grave della serie (§3, E1).

### Lezione 19 — 12/04/2026 · Non volere, piani del giorno, chiamare
- **Tema/grammatica:** `nemikhām` + congiuntivo (`bepazam`), `bastegi dāre`
  (dipende), programma in sequenza (`ba'desh…`), `tamās begiram … hālesho beporsam`,
  `hālet chetore?`.
- **Vocabolario:** `pirāhan, pārk, varzesh konam, bidār besham, self` (mensa),
  viaggio Barcellona/Madrid (`estādiyom, bebinam`), piscina (`māyo, estakhr, shenā`),
  `zabān-āmuz`.
- **Cultura:** `self` (سلف, mensa self-service universitaria in Iran) è realia
  autentico; `hālet chetore?` meriterebbe la coppia formale e la risposta rituale.
- **Valore:** medio-alto; molto personale (piani veri dell'utente) = ottimo per
  dialoghi, meno per vocaboli isolati (`estādiyom` sì, Barcellona/Madrid no).

### Lezione 20 — 03/05/2026 · `bāyad/nabāyad` + `chon` (riscrittura espansa, in inglese)
- **Tema/grammatica:** sistematizzazione completa: 5 verbi al congiuntivo
  (`bokhoram, benusham, bekharam, beram, beshuram`), `be + luogo` vs `pish-e + persona`,
  possessivo `-am` (`māshinam, durbinam, mādaram`), ezafe, pattern da memorizzare,
  3 mini-dialoghi, sezione correzioni dagli appunti grezzi.
- **Vocabolario:** stati (`gorosne, teshne, mariz, khaste, sālem, ālerzhi dāram,
  shekam dard, gelu dard, kār dāram`), cibo (`panir, kabāb, nān, felfel, alkol,
  sobhāne, shām, chiz/chizi`), temperatura (`garm vs dāq vs khonak vs sard` —
  distinzione fine e giusta), shopping (`māshin, mobāyl, durbin, tablet, belit,
  daste-ye bāzi, bāzār, pul nadāram, kār nemikone, gerān/arzān, qadimi/no`),
  luoghi (`doktor, safar, ta'tilāt, markaz-e shahr, Pādovā`), frasi sociali
  (`kheili vaghte nadidamet, moshkeli nist, safar kheili moheme, hafte-ye pish`).
- **Cultura:** la più ricca della serie: nān (barbari/sangak/lavāsh/taftun, non si
  butta), kabāb, bāzār come luogo sociale, consigli sul cibo a chi sta male,
  viaggiare a Nowruz. Manca ancora il nome del fenomeno: `ta'ārof`.
- **Valore:** il più alto delle 10. È già quasi un nodo dell'app; va tradotta,
  accorciata e resa interattiva, non riscritta.

### Lezione 21 — 10/05/2026 · `bāyad/nabāyad`, meteo, faccende, lavoro, sì/no
- **Tema/grammatica:** ripasso mirato del pattern con contrasto a tre
  `bāyad / nabāyad / nemikhām` (il quiz «perché A/B/C» è già scritto qui),
  `tasmim gereftan`, `āyā…?` formale vs intonazione parlata, `āre/bale`.
- **Vocabolario:** meteo/umore (`havā-ye abri, nārāhat mikone, hichi khabari nist`),
  natura (`kuh, zamin-e liz, bāruni, bedavam`), studio (`maqāle, emtehān dāram,
  kodum ketāb mofide? tārikhi/siyāsi`), casa/ospiti (`mehmān dāram, lāzānyā bepazam,
  boshqāb-hā ro beshuram`), lavoro (`kār-e jadid, mosābeqe dāram, zud bidār besham`),
  `azash khosham nemiād`.
- **Cultura:** `mehmān dāram` + cucinare per gli ospiti = ospitalità persiana in
  pratica; `hichi, khabari nist` è small talk autentico. Ancora niente `ta'ārof`.
- **Valore:** alto; insieme alla L20 forma il blocco finale «devo / non devo / non voglio».

---

## 2. Filo grammaticale complessivo (per la mappa dei nodi)

```
L12  dāram … mikonam            sto facendo (progressivo)
L13  sā'at-e … / budam / pish   orari, routine, passato di essere, …fa
L14–15 ru-ye / zir-e / tu …     dove sta la cosa (ezafe + posizioni)
L16  khordam (paradigma)        passato di khordan; ham- composti
L17  mikhām / bāyad + congiunt. voglio / devo fare
L18  pish-e persona, kheili vaghte…   piani, desideri, lettura
L19  nemikhām / bastegi dāre    non voglio, dipende, sequenze (ba'desh)
L20–21 bāyad/nabāyad/nemikhām + chon   devo / non devo / non voglio, perché…
```

Progressione sana e già ordinata: **la mappa dei nodi dell'app può seguire
quest'ordine** invece di inventarne uno nuovo. Buchi da colmare con nodi nuovi
(non importati): giorni della settimana completi, numeri oltre il contesto-orario,
colori in uso (nel JSON ci sono, L1), famiglia allargata, `ta'ārof` e formule di
cortesia, mesi persiani/Nowruz completo, imperativo cortese (`befarmāid`).

---

## 3. ERRORI nelle lezioni 12–21, con correzioni

Gravità: 🔴 insegna una forma sbagliata · 🟠 forma possibile ma innaturale/registro
sbagliato · 🟡 imprecisione di glossa/traslitterazione.

### 🔴 Da correggere sempre prima dell'importazione

| # | Dove | Errore | Correzione |
|---|------|--------|------------|
| E1 | L18 §1 | `man ba'dan bā dust-dokhtaram be sālon-e motāle'e **mirim**` — soggetto `man` (io) con verbo `mirim` (noi andiamo) | `man ba'dan bā dust-dokhtaram miram sālon-e motāle'e` (io) oppure `mā … mirim` (noi). L'esempio sotto la tabella corregge già in `mi-ram`, ma la riga-vocabolo resta sbagliata |
| E2 | L13 §6 | `**jā** lebās mikhari?` (ripetuto in tabella ed esempio) — manca il `ko-` | `kojā lebās mikhari?` = dove compri i vestiti? |
| E3 | L14 §3–4, L15 §3 | `baste` glossato «box / package» e usato in `tup dar baste ast`, `sag dar baste ast` | `baste` = pacco/pacco postale (o «chiuso»); scatola = `ja'be`. → `tup tu-ye ja'be-st`, `sag tu-ye ja'be-st`. Il JSON corregge la glossa in «package/parcel» ma lascia esempi ambigui |
| E4 | L21 §5, §7 | `nabāyad boshqāb-hā ro beshuram` tradotto «I **don't have to** / should not wash…»; idem `na, nabāyad be khāne beravam` = «No, I don't have to go home» | `nabāyad` = non devo / non dovrei (divieto/consiglio), **mai** «non ho bisogno di». «Non serve che…» = `lāzem nist boshqābā ro beshuram`. È l'errore semantico più pericoloso perché contraddice la distinzione (giusta) insegnata in L20–21 |
| E5 | L15 §4 | `chap **berō** / rāst **berō**` — `berō` con ō lunga non esiste | Imperativo parlato: `boro chap / chap boro`; formale `be chap berav`. Il JSON ha già `boro chap` giusto |
| E6 | L20 (passim) | `benosham, minosham` per نوشیدن | Tema `nush-`: formale `benusham, minusham`; parlato `benusham` resta con `u`. La L18 e il JSON (`benusham`) sono giusti, la L20 no. Idem tabella pronuncia: esempi di ī/ū con `mariz/durbin` (vocali brevi) e riga `sh: nosham → benosham` senza senso |
| E7 | L20 §6, §10 | `man nabāyad **in māshin** bekharam` (ripetuto nei pattern) senza marcatore d'oggetto | Oggetto definito → `ro`: `nabāyad in māshino bekharam chon gerāne`. Insegnare il pattern senza `ro` crea un'abitudine da disimparare |
| E8 | L21 §2, §5 | Infinito inventato: «subjunctive of **pazidan**/pokhtan», «of shostan/**shuridan**» | `pokhtan` (tema `paz-` → `bepazam`), `shostan` (tema `shur-` → `beshuram`). `pazidan/shuridan` non vanno presentati come infiniti standard |
| E9 | L13 §5 | `ba'd man piyāde-ravi mikonam` tradotto «Later I **will** go for a walk» | Presente abituale ≠ futuro: `ba'dan miram piyāde-ravi` / `ba'd az shām piyāde-ravi mikonam` (abitudine). Stesso slittamento in L17 `ākhar-e hafte sushi sefāresh midam va mikhoram` (intenzione, da etichettare come tale) |

### 🟠 Innaturale, registro mescolato, o pattern da non fossilizzare

- **L18 `mikhām ke…` come pattern generale** (`mikhām ke tirāmisu bokhoram`,
  `mikhām ke pish-e dust-dokhtaram beram`): con stesso soggetto il `ke` è pesante
  e libresco. Parlato: `mikhām tirāmisu bokhoram`. Il `ke` serve con soggetto
  diverso (`mikhām dust-dokhtaram biād`) o dopo `tasmim gereftan ke…` (L21, giusto).
- **L12 `dāram mikhābam` = «I am sleeping»**: chi dorme non lo dice; significa
  «sto andando a dormire / sono a letto». Glossare così, o usare `dāram miram bekhābam`.
- **L12 `be kār miravad`** vs uso reale `mire sare kār / miram sare kār` (L13 lo
  introduce bene): tenere solo la seconda come chunk; `be kār raftan` resta
  comprensibile ma non è la forma da automatizzare.
- **L12 `jāru kardan` = «to sweep / vacuum»**: `jāru` è la scopa; aspirare =
  `jāru barghi keshidan`. Glossa doppia da separare.
- **L12 `daryā khoshgel ast`**: `khoshgel` è colloquiale per persone/cose carine;
  per un paesaggio è più naturale `daryā kheili qashange / zibāst`. Ottimo caso
  quiz «perché qui qashang suona meglio di khoshgel?».
- **L15 `qabl-e kelās qahve minusham`**: `minusham` è formale; parlato
  `qabl az kelās qahve mikhoram` (il JSON corregge già con `ghabl az`).
  Idem `hengām-e dars` (formale) → parlato `moghe-e dars` (JSON) o
  `vaqti dars mikhundam, chāy khordam`.
- **L15 `ba'd-e varzesh McDonald's khordam`**: marchio come oggetto e `ba'd-e`
  libresco → `ba'd az varzesh ye chizi khordam / raftam McDonald's`.
- **L17 `āyā to sobhāne chāy mikhori?`**: `āyā` formale + `to/mikhori` informale
  nella stessa frase. Coppie coerenti: formale `āyā shomā … mikhorid?`,
  parlato `sobhune chāy mikhori?` (solo intonazione).
- **L17 `kuku qazā-ye mored-e alāqe-ye man ast`**: corretto ma da tema scritto.
  Parlato: `kuku qazā-ye morede alāqame` o semplicemente `kuku ro kheili dust dāram`.
- **L18 `che ketābi mikhuni?` glossato «Which books do you read?»** (plurale):
  è «che libro stai leggendo / che tipo di libri leggi?». E `man kam romān mikhānam`
  → ordine naturale `romān kheili kam mikhunam`.
- **L18 `vaqti in ketāb ro khāndam, mikhām un ketāb ro bekhānam`**: per «finire»
  serve `tamum kardan`: `vaqti in ketābo tamum kardam, mikhām un yeki ro bekhunam`.
- **L19 `hālesho beporsam`** (`mikhām hāl-esh ro beporsam`): comprensibile, ma
  naturale è `mikhām azash beporsam hālesh chetore`. Da usare come esempio
  «si può dire, ma così suona meglio».
- **L19 `bastegi dāre` senza etichetta** in tabella formale; JSON peggio:
  script `بسته گی دارد` spezzato e `dārad` formale con Finglish colloquiale `dāre`.
  Forma da insegnare: بستگی داره `bastegi dāre`; formale بستگی دارد `bastegi dārad`.
- **L20 `chon dar ta'tilāt ast`** («perché è in vacanza»): innaturale →
  `chon ta'tilāte` / `chon tu ta'tilātim`.
- **L20 `kheili vaqte to rā nadidam`**: `vaqte` colloquiale + `to rā` formale →
  parlato `kheili vaghte nadidamet`; formale `moddat-e ziādi ast ke shomā rā nadide-am`.
- **L20 correzione prescrittiva** «alkol benusham più corretto di bokhoram»:
  nel parlato `alkol khordan` è normale; `nushidan` è più preciso/formale.
  Non marcare sbagliata la forma colloquiale in un'app di parlato.
- **L20 `mobāyel / mobil`, `mobilam`**: موبایل = `mobāyl`; `mobil` (موبیل) è
  variante secondaria. Tenere una forma: `mobāyl, mobāylam`.
- **L21 dialogo A**: `hichi, khabari nist?` con punto interrogativo: è una
  risposta, non una domanda. E `emruz dust-dokhtaram tasmim migire` senza
  complemento è frase monca (la lezione stessa lo nota: completarla sempre).
- **L16 `boland` = «loud / tall»** da solo: «forte» si dice della voce
  (`sedā-ye boland`); `boland` da solo = alto/lungo. Glossa da contestualizzare.
- **L20 `sālem nist` = «it is unhealthy»**: detto di una persona significa
  «non sta bene»; «malsano» va ancorato al cibo (`in ghazā sālem nist`).

### 🟡 Traslitterazione e glosse da normalizzare

- Sistemi misti nelle stesse lezioni: `xāne` e `khāne`, `šāne` e `shune`,
  `dust` e `doost`, `muyam` (L12/L21) vs parlato `muhām` (JSON, meglio: i capelli
  sono plurale), `sālōn` (L15/L18/L19, ō sbagliata) → `sālon`,
  `entexāb/tašviq/moqāyese` (x/š accademici) → `entekhāb/tashviq/moqāyese`.
- `shish` (L13) presentato come forma base di شش: formale `shesh`, parlato
  teheranese `shish`. Etichettare, non sostituire in silenzio.
- `nārgil / nārgili` (L15) non sono sinonimi: `nārgil` = noce di cocco,
  `nārgili` = al cocco (aggettivo).
- `goldān` (L15) glossato «plant pot» ma tradotto «the plant» nell'esempio:
  è il vaso; la pianta è `gol / giyāh`.
- `kafsh` singolare per «the white shoes and the brown shoes» (L12):
  paio = `kafshā` o `ye joft kafsh`.
- `boxoram` vs `bexoram` (L17/L20): non sono due ortografie; lo script بخورم è
  uno, la pronuncia parlata è `bokhoram`, la lettura formale `bekhoram`.
  Per un'app Finglish di parlato la forma da mostrare è **`bokhoram`**, con nota.

---

## 4. Il backup JSON: struttura e qualità

### 4.1 Struttura reale (misurata, non dichiarata)

```
{ lessons[24], points: 3122, flaggedIds: [], progress: {}, schemaVersion: 3,
  contentVersion: 3, settings: {soundEnabled}, currentStreak, longestStreak, … }
lessons[] = { id, title, description, createdAt, words[] }
words[]   = { id, farsi, pinglish, english, notes?, exampleSentence?,
              exampleSentenceEnglish?, audioPath? }
```

- 24 lezioni = Lesson 0–21 + Homework 1–2; **1129 voci** totali.
- **Gli `id` non corrispondono ai titoli** e l'ordine è inaffidabile:
  `lesson-23` = «Lesson 21», `lesson-22` = «Lesson 20», `lesson-20` = «Lesson 19»,
  `lesson-19` = «Lesson 18», `lesson-17` = «Lesson 17», `lesson-16` = «Lesson 16»;
  mancano gli id `lesson-18` e `lesson-21`; Homework 2 sta prima della Lesson 0,
  Homework 1 in fondo. → All'importazione: chiave = titolo/numero dichiarato,
  mai `id` né posizione nell'array.
- Dimensioni molto diseguali: Lesson 20 = 117 voci, Lesson 21 = 75,
  Lesson 19 = 25, Lesson 15 = 37. Le lezioni 20–21 JSON sono gonfiate da
  frammenti flessi (vedi sotto); la 19 è invece già quasi una shortlist.
- Campi: `farsi/pinglish/english/id` presenti 1129/1129; `notes` 1121 (mancano
  8, tutte in Lesson 16, inclusa `nowruz`); `exampleSentence(+English)` 1099
  (mancano le 30 della Lesson 0); `audioPath` 937 — **assente in tutte le
  192 voci delle Lesson 20–21**. I path (`audio/fa/<hash>.mp3`) sono solo
  riferimenti: nel backup non c'è l'audio, e la qualità/voce di quei file è
  da verificare prima di riusarli (requisito utente: voce persiana nativa).
- 280 voci su 1129 sono **chunk multi-parola** in pinglish: è un pregio
  (si impara parlato, non lemmi), ma mescola tipi diversi senza etichetta:
  lemmi (`ketāb`), chunk (`mehmān dāram`), frammenti flessi (`beri, bokoni,
  tamizan, lize, mofide`), frasi intere (`bāyad ghazā bepazi?`).
  Un quiz deve sapere di che tipo è la voce, altrimenti chiede «come si dice
  *they are clean*?» come se fosse una parola del dizionario.

### 4.2 Duplicati e incoerenze (misurati)

| Misura | Valore |
|---|---|
| Righe totali | 1129 |
| Forme `farsi` distinte (ZWNJ normalizzato) | 787 → **342 righe duplicate (30%)**, 183 chiavi duplicate |
| Coppie `farsi+pinglish` identiche duplicate | 251 righe extra |
| Stessa forma persiana con pinglish/glossa divergente | **124 forme** |
| `chon` (perché) | 10 volte · `khune`, `ghazā`, `mikhoram`, `ro` 8 volte · `sobhune, miram, raftam, resturān, hichi` 6 volte |
| Note che citano registro (spoken/colloquial/formal/casual/Tehrani) | 456/1129 (40%) — punto di forza |
| Note con contenuto culturale esplicito | ~10/1129 — punto debole |
| Esempi in script persiano | 396 · **esempi solo in pinglish latino: 703** · senza esempio: 30 |

La ripetizione tra lezioni è didatticamente sensata (ripasso), ma come database
va deduplicata: una voce canonica + occorrenze per lezione, non 8 schede `ghazā`.

### 4.3 Almeno quattro sistemi di traslitterazione convivenuti

1. **Lesson 0**: maiuscole, niente diacritici — `Salam, Chetori?, Khoshbakhtam, Lotfan`.
2. **Sistema `â`**: 289 occorrenze (`ketâb, ghazâ, bâ, kâr, boshghâb`) — lezioni 3,4,6–11,14,16,17, homework 2.
3. **Sistema `ā`**: 251 occorrenze (`ketāb, ghazā, bāyad`) — lezioni 1,2,5,12,13,18–21, homework 1.
4. **ASCII piatto**: Lesson 15 (`daneshgah, ketabkhune, ghabl az, kojaast?`).
5. **Accademico** sparso: `xāne, xaridan, piš-e, šenā, sālōn, doost dāštan` (Lesson 18–19).

Conseguenze concrete sulla stessa parola: `khune` vs `khoone` (خونه, 4+4 volte),
`ghazā` vs `qazā` vs `ghazâ` (غذا), `doostam` vs `dustam`, `mikhām` vs `mikham`,
`emruz` vs `emrooz` vs `Emruz`, `boshqāb` vs `boshghâb`, `mehmāni` vs `mehmooni`.
Per un utente che legge **solo Finglish**, due grafie = due parole diverse.
Normalizzazione obbligatoria (§5.1) prima di qualsiasi importazione.

### 4.4 Errori e trappole specifiche del JSON

- 🔴 **Script urdu nella Lesson 18** (`lesson-19`): 29 voci su 42 contengono
  ھ (U+06BE) al posto di ه: `تشنھ، میخواھم کھ، چھار`. Rompe TTS, ricerca e
  lettura; da normalizzare `ھ→ه` (e `کھ→که`) e reintrodurre ZWNJ/punteggiatura.
- 🔴 **Omonimi collassati senza disambiguazione**: نه = `na` (no, 3 volte) e
  `noh` (nove, Lesson 13); تو = `to` (tu) e `too/tu` (in, dentro — parlato di در,
  6 volte, mai segnalato come omonimo di «tu»); رو = `ro` (marcatore oggetto) e
  `roo/ru` (sopra, da روی) nella stessa Lesson 14 con note diverse.
  Sono esattamente i casi in cui il quiz deve spiegare «perché A e B si possono
  dire entrambi, ma significano cose diverse».
- 🟠 **Note AI senza senso** (da non importare mai verbatim), esempi reali:
  Lesson 12 `dāram ketāb mikhoonam` → nota «Spoken: "I sing" → "I sing"»;
  `in ye yāddāshte` → «Yeh instead of İk»; Lesson 14 `komod` → «"To Camden" =
  they're in the wardrobe»; `beyne` → nota su `vaysa` che non c'entra;
  `roo` → «"est" often becomes "-eh": "table"»; Lesson 15 `boro chap` →
  «A polite version would be cut left»; `dust dashtam` → «objects usually take rou».
  Le note sembrano traduzioni automatiche di note persiane con i termini persiani
  tradotti via: il senso si perde proprio dove serviva l'esempio.
- 🟠 **Esempi in pinglish con refusi** che insegnerebbero grafie sbagliate:
  Lesson 1 `aromtr bego`, `soorati kheili mlose`, `in sfid ya krm?`,
  `esmet chie? man fabioam` (nome personale nell'esempio); Lesson 8–9 esempi
  ripetuti identici in campo inglese (`chai mikhori?` / `chai mikhori?`).
  703 esempi latini vanno rigenerati in Finglish normalizzato + italiano,
  non importati.
- 🟠 **Script parlato vs pinglish formale nella stessa voce**: `مهمون دارم`
  con pinglish `mehmān dāram` (dovrebbe essere `mehmun dāram` o script مهمان دارم);
  `بسته گی دارد` con pinglish `bastegi dāre`. La voce deve dichiarare un registro
  e rispettarlo in tutti i campi.
- 🟡 Glosse generiche/riempitivo: `shir` → nota «Beverage» / «Liquid noun.»;
  `xāne` → «Building for living»; note < 40 caratteri in 321 voci.
- 🟡 `points/streak/progress` nel backup sono stato della vecchia app:
  non importare come progresso dell'utente nella nuova (progress vuoto, streak 1).

### 4.5 Esempi di voci buone (modello da seguire)

| Voce | Perché è buona |
|---|---|
| `nabāyad` vs `nemikhām` (Lesson 21) | Distinzione d'uso esplicita nella nota: obbligo ≠ desiderio |
| `pish-e doostam` / `be pārk` | Pattern con regola d'uso (persona vs luogo), esempio coerente |
| `azash khosham nemiād` | Chunk parlato vero, con forma formale nella nota |
| `saram sholuq bud` (Lesson 13) | Idiom autentico, glossa letterale + senso |
| `berim ba'di` | Frase da classe riusabile subito |
| `dāram khune ro morattab mikonam` (Lesson 12) | Conversione colloquiale completa e coerente della L12 formale |
| `moghe-e dars chāy mikhoram`, `hichi nakhordam` (Lesson 15) | Corregge in parlato le forme libresche della L15 |
| `sir` con nota omonimo (aglio / sazio) | Disambiguazione esplicita, modello per نه/تو/رو |
| `bāzār` con nota culturale (Lesson 20) | Una delle poche note culturali: bazaar come luogo sociale |
| `kār` con avviso `khar` = asino | Trappola fonetica reale per un italiano, ben segnalata |

### 4.6 Esempi di voci cattive (da scartare o riscrivere)

| Voce | Problema |
|---|---|
| `roo` «on» (Lesson 14) | Script رو ambiguo + nota incomprensibile |
| `komod` (Lesson 14) | Nota «To Camden…» senza senso |
| `boro chap` (Lesson 15) | Nota «polite version would be cut left» |
| `تشنھ / میخواھم کھ` (Lesson 18) | Script urdu ھ, ZWNJ assenti |
| `بسته گی دارد` (Lesson 19) | Script spezzato, registro misto |
| `nowruz` (Lesson 16) | Nessuna nota: la voce più culturale è la più vuota |
| `shir` nota «Beverage» | Nota riempitivo, nessuna informazione |
| Voci Lesson 0 senza esempio | 30 voci nude; e grafia `Salam/Chetori?` fuori sistema |

---

## 5. Regole di importazione consigliate

### 5.1 Normalizzazione Finglish (una sola grafia)

`kh` (خ), `gh` (غ/ق, che nel parlato teheranese si fondono), `sh ch zh`,
`ā` per ا/آ lunga, `u` mai `oo` (`khune, dust, sobhune` — scegliere la forma
parlata e tenerla), niente `â/x/š/č/ō`, niente maiuscole iniziali.
Ogni voce dichiara `register: colloquiale | formale | neutro` e, se esiste la
coppia, la forma dell'altro registro (§7) per il toggle «quale registro imparo».

### 5.2 Schema voce consigliato

```
id stabile (slug dal Finglish, non lesson-N) · tipo: lemma|chunk|pattern|frase
finglish (colloquiale) · finglish_formale? · script_fa (per TTS, registro coerente)
italiano · inglese_sorgente (solo riferimento interno)
esempio_finglish · esempio_italiano · nota_registro? · nota_cultura?
fonte: lezione 12–21 / JSON lesson-X · audio: TTS da script, voce nativa m/f
```

### 5.3 Processo

1. Deduplica su forma persiana normalizzata → 787 candidate, non 1129.
2. Applica le correzioni §3 e §4.4; rigenera esempi e note (mai verbatim dal JSON).
3. Traduci le glosse in italiano dal persiano, non dall'inglese del JSON.
4. Importa solo la shortlist §6 (~130 voci); il resto resta archivio consultabile
   per i nodi quotidiani futuri, non contenuto pubblicato in blocco.
5. Ogni nodo: 1 pattern grammaticale + 8–14 voci + 1 dialogo Stories +
   quiz con spiegazione «perché A/B/C si può dire» (registro, omonimo, collocazione).

---

## 6. Shortlist curata da importare (~130 voci, 12 nodi)

Criteri: frequenza nel parlato, riuso tra lezioni, valore come chunk, potenziale
culturale, quizabilità. Escluse: liste isolate (animali/oggetti L15), nomi propri
(Barcellona, Madrid, McDonald's), frammenti flessi ridondanti delle Lesson 20–21
JSON, duplicati. Glossa italiana; registro colloquiale salvo nota.

### Nodo 1 — Che stai facendo? (L12) · pattern `dāram … mikonam`
`dāri chi-kār mikoni?` che stai facendo? · `dāram kār mikonam` sto lavorando ·
`dāram fārsi yād migiram` sto imparando il persiano · `alān vaqt nadāram` ora non ho tempo ·
`dāram khune ro morattab mikonam` sto riordinando casa · `dāram khune ro jāru mikonam` sto scopando/aspirando ·
`dāram muhāmo shune mikonam` mi sto pettinando · `dāram bidāret mikonam` ti sto svegliando ·
`dāram ketāb/maghāle mikhunam` sto leggendo un libro/articolo ·
`dāram be khunevādam zang mizanam` sto chiamando la famiglia ·
`dāram musiqi/āhang gush midam` sto ascoltando musica/una canzone ·
`chon` perché · aggettivi-complimento: `khoshgel` carino/a, `khosh-akhlāq` di buon carattere,
`khosh-ru` sorridente/accogliente, `khosh-heykal` in forma, `khosh-raftār` beneducato

### Nodo 2 — Orari e routine (L13) · pattern `sā'at-e …`
`sā'at chande?` che ore sono? · `chand sā'at?` quante ore? · `haft o nim` le sette e mezza ·
`bidār misham` mi sveglio · `sā'at chand bidār mishi?` a che ora ti svegli? ·
`miram sare kār` vado al lavoro · `miram khune` vado a casa · `key miri khune?` quando vai a casa? ·
`berim ba'di` andiamo avanti / il prossimo · `doshanbe kelas dāri?` lunedì hai lezione? ·
`hafte-ye pish` la settimana scorsa · `māh-e pish` il mese scorso ·
`saram sholuq bud` ero impegnatissimo · `mariz budam/budi?` ero/eri malato? ·
`omidvāram` spero · `be zudi` presto · `piyāde-ravi mikonam` faccio una passeggiata ·
`hamrāhi mikonam … tā istgāh-e otobus` accompagno … fino alla fermata

### Nodo 3 — Dove sta? Casa e posizioni (L14–15) · pattern `X tu/ru-ye/zir-e Y-e`
`kojāst?` dov'è? · `tu` in/dentro (parlato) · `ru-ye` sopra · `zir-e` sotto ·
`kenār-e` accanto a · `beyn-e … o …` tra … e … · `posht-e` dietro · `bālā-ye` sopra (in alto) ·
`ja'be` scatola (≠ `baste` pacco) · `yakhchāl` frigo · `kābinet` mobile cucina ·
`komod` armadio · `takht` letto · `otāq-e khāb` camera da letto · `miz` tavolo ·
`kif / kule-poshti` borsa/zaino · `boshqāb` piatto · `livān` bicchiere ·
`mobl / sandali` divano/sedia · `hichi ru miz nist` non c'è niente sul tavolo ·
`gard o khāk` polvere · `zirzamin` cantina · `anjām midam / anjām dādam` faccio / ho fatto (le faccende)

### Nodo 4 — Università, direzioni, cucina al passato (L15)
`dāneshgāh` università · `ketābkhune` biblioteca · `sālon-e motāle'e` sala studio ·
`ehtemālan` probabilmente · `qabl az kelās` prima della lezione ·
`boro chap / boro rāst` vai a sinistra/destra · `pokhtam` ho cucinato ·
`dorost kardam` ho preparato · `khordam` ho mangiato/bevuto ·
`ba'd az varzesh` dopo lo sport · `moghe-e dars` mentre studio/studiavo ·
`hichi nakhordam` non ho mangiato niente · `roghan, sir, felfel-e qermez` olio, aglio, peperoncino ·
`sag, gorbe` cane, gatto (solo questi due dalla lista animali)

### Nodo 5 — Nowruz e regali (L16, da espandere culturalmente, §6.3)
`nowruz` Capodanno persiano · `sāl-e no mobārak` buon anno nuovo (da aggiungere) ·
`kādu gereftam / kādu dādam` ho ricevuto/fatto un regalo ·
`ghazā-ye irāni` cibo iraniano · `nimru` uova fritte · `shirini` dolci/pasticcini ·
`qors khordam` ho preso una medicina · `pariruz` l'altro ieri ·
`qabl az khāb / ba'd az shām` prima di dormire / dopo cena

### Nodo 6 — Persone intorno a te (L16) · pattern `ham-`
`hamsāye` vicino di casa · `hamkār` collega · `hamkelāsi` compagno di classe ·
`hamsar` coniuge · `dust-dokhtar / dust-pesar` fidanzata/o · `khunevāde` famiglia ·
`sar-o-sedā mikone` fa rumore · `motefāvet` diverso · `khaste-konande` noioso ·
`tekrāri` ripetitivo · `āyā midāni?` lo sai? (formale) / `miduni?` (parlato)

### Nodo 7 — Voglio / devo fare (L17) · pattern `mikhām/bāyad + congiuntivo`
`mikhām … bokhoram` voglio mangiare · `bāyad nāhār bokhoram chon gorosne-am` devo pranzare perché ho fame ·
`bāyad beram supermārket` devo andare al supermercato · `sefāresh midam` ordino ·
`ākhar-e hafte` il weekend · `estefāde mikonam az…` uso… ·
`bishtar/kamtar dust dāram` mi piace di più/di meno · `gusht, peste, tut-farangi, tond` carne, pistacchio, fragola, piccante ·
`kuku` (kuku sabzi) · `vaqt nadāram` non ho tempo · `ki midune?` chi lo sa? ·
`vaqti marizam, qors mikhoram` quando sono malato prendo una medicina

### Nodo 8 — Piani e desideri (L18) · `pish-e persona` vs `be luogo`
`ba'dan` più tardi · `mikhām bastani bokhoram` voglio un gelato ·
`teshne-am, mikhām āb benusham` ho sete, voglio bere acqua ·
`kheili vaghte tirāmisu nakhordam` è da tanto che non mangio tiramisù ·
`mikhām gol bekharam` voglio comprare fiori · `mikhām be dust-dokhtaram kādu bedam` voglio fare un regalo alla fidanzata ·
`mikhām beram pish-e dustam` voglio andare dal mio amico ·
`mikhām dar māh-e mey beram safar` a maggio voglio partire ·
`romān, dāstān` romanzo, storia · `vaqt dāram` ho tempo ·
`mikhām ākhar-e hafte khune ro tamiz konam` nel weekend voglio pulire casa ·
`soqhāti` souvenir-regalo

### Nodo 9 — Non voglio, dipende, sequenze (L19)
`nemikhām ghazā bepazam` non voglio cucinare · `bastegi dāre` dipende ·
`ba'desh` dopo / poi · `mikhām sā'at-e hasht bidār besham` voglio svegliarmi alle 8 ·
`mikhām dar pārk varzesh konam` voglio allenarmi al parco ·
`mikhām bā dustam tamās begiram` voglio chiamare il mio amico ·
`hālet chetore?` come stai? · `pirāhanet ro dust dāram` mi piace la tua camicia ·
`estakhr, shenā yād migire` piscina, sta imparando a nuotare · `zabān-āmuz` studente di lingua

### Nodo 10 — Devo / non devo, perché… (L20) · pattern `bāyad/nabāyad … chon …`
`bāyad ghazā bokhoram chon gorosne-am` · `nabāyad qahve benusham chon dāghe` non devo bere il caffè perché è bollente ·
`garm / dāq / khonak / sard` caldo / bollente / fresco / freddo ·
`bāyad māshin-e no bekharam chon māshinam kheili qadimie` ·
`nabāyad in māshino bekharam chon gerāne` · `gerān / arzān` caro/economico ·
`pul nadāram` non ho soldi · `kār nemikone` non funziona ·
`bāyad az bāzār gusht bekharam` · `bāzār` bazaar · `nān, kabāb, panir` pane, kebab, formaggio ·
`bāyad beram pish-e doktor chon marizam` · `bāyad beram khune chon khaste-am` ·
`shekam dard / gelu dard dāram` ho mal di pancia/gola · `ālerzhi dāram` sono allergico ·
`kheili vaghte nadidamet` è da tanto che non ti vedo · `moshkeli nist` nessun problema ·
`hafte-ye pish mādaram umad Pādovā, markaz-e shahr ro didim` (dialogo personale, da tenere)

### Nodo 11 — Meteo, umore, ospiti, lavoro (L21)
`hichi, khabari nist` niente, nessuna novità · `havā abrie / bārūnie` è nuvoloso/piove ·
`havā-ye abri mano nārāhat mikone` il cielo nuvoloso mi rattrista ·
`tasmim migire` decide · `nabāyad beram kuh chon zamin lize` non devo andare in montagna perché il terreno è scivoloso ·
`nabāyad beram bedavam` non devo andare a correre · `mehmuni` festa ·
`azash khosham nemiād` non mi piace (lui/lei) · `bāyad maqāle bekhunam chon emtehān dāram` ·
`kodum ketāb mofide?` quale libro è utile? · `mehmān dāram, bāyad lāzānyā bepazam` ho ospiti, devo cucinare le lasagne ·
`bāyad boshqābā ro beshuram` devo lavare i piatti · `chand ruz pish` qualche giorno fa ·
`in hafte mosābeqe dāram` questa settimana ho una gara · `kār-e jadid` nuovo lavoro
(⚠️ `khar` = asino) · `bāyad zud bidār besham chon bāyad beram sare kār` ·
`āre / bale` sì (colloquiale/formale) · `bāyad ghazā bepazi?` devi cucinare tu?

### Nodo 12 — Trasporti e uscite (L14, recupero)
`bā dustam raftam sinamā` sono andato al cinema con il mio amico ·
`bā qatār / bā havāpeymā` in treno/aereo · `az Pādovā be Veniz raftam` ·
`in kādu barāye toe` questo regalo è per te · `forushande, maqāze` commesso, negozio ·
`ham` anche · `belit` biglietto · `ta'tilāt` vacanze

### 6.3 Da aggiungere (cultura persiana, non presente nelle fonti)
Non importazione ma scrittura nuova, coerente con la richiesta dell'utente
(cultura persiana, non stato islamico):
- **Nowruz completo**: `haft-sin` (i sette simboli), `sāl-e no mobārak`,
  `eydi` (dono di Capodanno), `sabzi polo bā māhi`, `chahārshanbe suri`,
  `sizdah bedar`, `kuku sabzi` (collega Nodo 5 e 7).
- **`ta'ārof`**: cortesia rituale (offrire/rifiutare, `befarmāid` prego/accomodati,
  `qābel nadāre` «non vale niente» detto di un dono, `dastet dard nakone` grazie
  per il lavoro/cibo) — spiega i consigli sul cibo di L20 e l'ospitalità di L21.
- **Tavola**: `chāy` come rito sociale, `nān-e sangak/barbari`, `ghormeh sabzi`,
  `fesenjān`, `tahdig` (la crosta croccante del riso).
- **Geografia affettiva**: `shomāl` = il nord/Caspio (già accennato in una nota
  JSON su `daryā khoshgele`), `soqhāti` come obbligo sociale del viaggiatore.

---

## 7. Coppie colloquiale ↔ formale (per il toggle registro e i quiz A/B/C)

Le fonti contengono già quasi tutte le coppie, ma sparse e senza etichetta
coerente. Questa è la tabella canonica da usare nell'app: a sinistra la forma
da **dire**, a destra quella da **riconoscere** (scritto/formale).

| Colloquiale (parlato) | Formale/scritto | Italiano |
|---|---|---|
| `mikhām / nemikhām` | `mixāham / nemixāham` | voglio / non voglio |
| `mikhāy?` | `mixāhi?` | vuoi? |
| `miram / miri / mire / mirim` | `miravam / miravi / miravad / miravim` | vado / vai / va / andiamo |
| `beram / beri / bere` | `beravam / beravi / beravad` | (che io/tu/lui) vada |
| `mikhunam / bekhunam` | `mixānam / bexānam` | leggo / (che) legga |
| `bokhoram` | `bekhoram` (lettura formale) | (che) mangi/beva/prenda |
| `misham / mishi / mishe` | `mishavam / mishavi / mishavad` | divento / mi sveglio (`bidār misham`) |
| `besham` | `beshavam` | (che) diventi/mi svegli |
| `midam / mide` | `midaham / midahad` | do / dà |
| `migiram / migire` | `migiram / migirad` | prendo / prende |
| `mikonam / mikone` | `mikonam / mikonad` | faccio / fa |
| `khune` | `khāne` | casa |
| `sobhune` | `sobhāne` | colazione |
| `khunevāde` | `khānevāde` | famiglia |
| `mehmuni / mehmun` | `mehmāni / mehmān` | festa / ospite |
| `un / unā` | `u / ānhā` | lui-lei / loro |
| `in-o / un-o / mano` | `in rā / ān rā / man rā` | questo / quello / me (oggetto) |
| `…-ro / …-o` | `… rā` | marcatore d'oggetto |
| `tu-ye …` | `dar …` | in/dentro… |
| `…-e` (`havā abrie`) | `… ast` (`havā abri ast`) | è… |
| `…-an` (`boshqābā tamizan`) | `… hastand` | sono… (plurale) |
| `āre` | `bale` | sì |
| `chetore?` (`hālet chetore?`) | `chetor ast?` | com'è? / come stai? |
| `kodum?` | `kodām?` | quale? |
| `dige` (`ye jā-ye dige`) | `digar` | altro / un altro posto |
| `bastegi dāre` | `bastegi dārad` | dipende |
| `ki midune?` | `ki midānad?` | chi lo sa? |
| `shish` | `shesh` | sei |
| `sā'at chande?` | `sā'at chand ast?` | che ore sono? |
| domanda con intonazione (`bāyad ghazā bepazi?`) | `āyā bāyad ghazā bepazi?` | devi cucinare? |
| `dāri chi-kār mikoni?` | `che kār mikonid?` (lei/voi) | che stai facendo? |
| `nadidamet` | `shomā rā nadide-am` | non ti ho visto |
| `azash khosham nemiād` | `az u khosham nemiāyad` | non mi piace |
| `sare kār miram` | `be kār miravam` | vado al lavoro |
| `zang mizanam` | `tamās migiram` | telefono/chiamo |
| `qahve mikhoram` | `qahve minusham` | bevo caffè |
| `moghe-e dars` | `hengām-e dars` | mentre studio |
| `ba'd az … / qabl az …` | `ba'd-e … / qabl-e …` | dopo… / prima di… |

**Quiz «perché A/B/C si può dire» già pronti da queste fonti:**
1. `nabāyad beram` (non devo andare) vs `nemikhām beram` (non voglio andare)
   vs `lāzem nist beram` (non serve che vada) — tre significati, L20–21 + E4.
2. `beram pish-e dustam` (dal mio amico) vs `beram be pārk` (al parco):
   persona → `pish-e`, luogo → `be`.
3. `ghazā bokhoram` vs `āb benusham` vs `qors bokhoram`: `khordan` copre
   mangiare/bere/prendere; `nushidan` è preciso/formale per i liquidi.
4. `daryā qashange` vs `daryā khoshgele`: registro e tipo di referente.
5. نه `na` (no) vs `noh` (nove); تو `to` (tu) vs `tu` (dentro); رو `ro`
   (oggetto) vs `ru-ye` (sopra): omonimi da script identico, senso dal contesto.
6. `āyā … mikhori?` (misto, da evitare) vs `… mikhori?` vs `āyā … mikhorid?`:
   coerenza di registro nella stessa frase.

---

## 8. Verdetto finale

- **Lezioni 12–21**: materiale autentico, personale e progressivo; le 20–21 sono
  già quasi contenuto d'app. Vanno tradotte in italiano, accorciate e corrette
  (§3), non riscritte da zero.
- **JSON**: prezioso come **conversione colloquiale** delle stesse lezioni e come
  archivio (787 forme distinte), inutilizzabile come importazione diretta:
  duplicati 30%, 4+ grafie, 703 esempi latini con refusi, note AI guaste,
  script urdu in una lezione, niente italiano, niente audio per le ultime due.
- **Importazione consigliata**: shortlist §6 (~130 voci, 12 nodi nell'ordine
  delle lezioni), coppie di registro §7 come dato strutturato, cultura aggiunta
  §6.3, schema e processo §5. Il resto del JSON resta riserva per i nodi
  quotidiani futuri, da pescare voce per voce con le stesse regole.
