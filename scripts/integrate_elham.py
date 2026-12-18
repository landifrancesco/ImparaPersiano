#!/usr/bin/env python3
"""Integra le vecchie lezioni dell'utente (Elham, nov 2025-mag 2026) in
ImparaPersiano v1.5: contenuti corretti e riscritti, non importati grezzi.
Idempotente: rimuove le lezioni dayNumber>=6 e le carte topic 'Elham' prima
di reinserirle. Preserva progressi/XP/serie/carte esistenti nel seed."""
import json, os, copy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = os.path.join(ROOT, 'data', 'seed.json')

def D(nome, genere, fa, it, tts):  # battuta dialogo
    return {"nome": nome, "genere": genere, "finglish": fa, "italiano": it, "tts_fa": tts}

def P(fa, it, nota, tts, registro=None, variante=None, voce="femminile"):
    # v2.0: niente sistema registro; argomenti legacy ignorati.
    return {"finglish": fa, "italiano": it, "nota_it": nota, "tts_fa": tts,
            "voce": voce}

def V(registro, fa, tts, nota):
    return None  # v2.0: varianti di registro rimosse

def scelta(situazione, battuta, opzioni):
    return {"situazione_it": situazione, "battuta": battuta, "opzioni": opzioni}

def opzione(fa, it, nota, tts, reazione):
    return {"finglish": fa, "italiano": it, "nota_it": nota, "tts_fa": tts, "reazione": reazione}

def cultura(titolo, testo, fa, it, nota, tts):
    return {"titolo_it": titolo, "testo_it": testo,
            "espressione": {"finglish": fa, "italiano": it, "nota_it": nota, "tts_fa": tts}}

LESSONS = []

# ---------- Giorno 6 · Casa e routine (budan, khune) ----------
LESSONS.append(dict(day=6, date="2026-12-20", topic="Casa e routine",
  titolo="A casa: la mia giornata",
  dialogo=[
    D("Elham","femminile","sobh bekheir! emruz khune-i?","Buongiorno! Oggi sei a casa?","صبح بخیر! امروز خونه‌ای؟"),
    D("Francesco","maschile","aare, emruz khune-am. kaar mikonam.","Sì, oggi sono a casa. Lavoro.","آره، امروز خونه‌ام. کار می‌کنم."),
    D("Elham","femminile","manam khune-am. sobhune khordi?","Anch'io sono a casa. Hai fatto colazione?","منم خونه‌ام. صبحونه خوردی؟"),
    D("Francesco","maschile","na, hanooz nakhordam. chaai mikhori?","No, non ancora. Bevi un tè?","نه، هنوز نخوردم. چایی می‌خوری؟"),
    D("Elham","femminile","aare, merci. khune ro tamiz kardam, khaste-am!","Sì, grazie. Ho pulito casa, sono stanca!","آره، مرسی. خونه رو تمیز کردم، خسته‌ام!"),
    D("Francesco","maschile","aafarin! beshin, chaai miyaaram.","Brava! Siediti, porto il tè.","آفرین! بشین، چایی میارم."),
  ],
  scelte=[
    scelta("Elham ti chiede se oggi sei a casa.",
      D("Elham","femminile","emruz khune-i?","Oggi sei a casa?","امروز خونه‌ای؟"),
      [opzione("aare, khune-am. kaar mikonam.","Sì, sono a casa. Lavoro.",
        "khune-am = sono a casa: nel parlato il verbo «essere» si attacca alla parola (-am = sono io).",
        "آره، خونه‌ام. کار می‌کنم.",
        D("Elham","femminile","khube! manam khune-am.","Bene! Anch'io sono a casa.","خوبه! منم خونه‌ام.")),
       opzione("man dar khaane hastam.","Io sono in casa (formale).",
        "Corretta ma formale/scritta: dar khaane hastam suona da libro. Con gli amici si dice khune-am.",
        "من در خانه هستم.",
        D("Elham","femminile","che rasmi! begu khune-am.","Che formale! Di' khune-am.","چه رسمی! بگو خونه‌ام.")),
       opzione("khune khube.","La casa è bella.",
        "khube = è buona/bella: parli della casa, non di te. Per «sono a casa» serve khune-am.",
        "خونه خوبه.",
        D("Elham","femminile","khune khube, vali to kojaa-i?","La casa è bella, ma tu dove sei?","خونه خوبه، ولی تو کجایی؟"))]),
    scelta("Hai pulito casa e sei stanco/a: dillo a Elham.",
      D("Elham","femminile","chetori? khaste-i?","Come stai? Sei stanco/a?","چطوری؟ خسته‌ای؟"),
      [opzione("aare, khune ro tamiz kardam. khaste-am.","Sì, ho pulito casa. Sono stanco/a.",
        "khune ro: quel ro segna l'oggetto («la casa» come cosa pulita). Senza ro la frase zoppica.",
        "آره، خونه رو تمیز کردم. خسته‌ام.",
        D("Elham","femminile","beshin, chaai bokhor.","Siediti, bevi un tè.","بشین، چایی بخور.")),
       opzione("man khaane tamiz kardam.","Ho pulito casa (senza ro).",
        "Manca ro dopo khaane: l'oggetto definito lo vuole. E khaane è la forma formale di khune.",
        "من خانه تمیز کردم.",
        D("Elham","femminile","khune ro tamiz kardi? aafarin!","Hai pulito casa? Brava!","خونه رو تمیز کردی؟ آفرین!")),
       opzione("khune tamize.","La casa è pulita.",
        "Vero, ma non dici che l'hai pulita tu né che sei stanco: tamiz kardam = ho pulito.",
        "خونه تمیزه.",
        D("Elham","femminile","aare, kheyli tamize!","Sì, è pulitissima!","آره، خیلی تمیزه!"))]),
  ],
  frasi=[
    P("emruz khune-am","oggi sono a casa","Colloquiale: khune (casa) + -am (sono). Formale: dar khaane hastam.","امروز خونه‌ام",
      variante=V("formale","emruz dar khaane hastam","امروز در خانه هستم","Formale/scritto: khaane e hastam per intero. A voce, tra amici, khune-am.")),
    P("sobhune khordi?","hai fatto colazione?","khordi = hai mangiato (passato). La colazione si «mangia»: sobhune khordan.","صبحونه خوردی؟",
      variante=V("formale","sobhaane khordid?","صبحانه خوردید؟","Con shomaa (Lei/voi): sobhaane e khordid, più formale e gentile.")),
    P("hanooz nakhordam","non ho ancora mangiato","hanooz = ancora; na- davanti al verbo lo nega: nakhordam = non ho mangiato.","هنوز نخوردم"),
    P("khune ro tamiz kardam","ho pulito casa","ro dopo l'oggetto definito: khune ro. Nel formale diventa raa: khaane raa.","خونه رو تمیز کردم",
      variante=V("formale","khaane raa tamiz kardam","خانه را تمیز کردم","Formale: khaane raa. Colloquiale: khune ro. Stessa frase, due registri.")),
    P("khaste-am, beshinam?","sono stanco/a, mi siedo?","khaste-am = sono stanco/a. beshin = siediti, beshinam = mi siedo (congiuntivo dopo... qui è proposta).","خسته‌ام، بشینم؟"),
    P("chaai miyaaram","porto il tè","miyaaram = porto (da aavardan). Il chaai è il primo gesto di ospitalità persiana.","چایی میارم"),
  ],
  cultura=cultura("La casa è il cuore",
    "Nella cultura persiana la casa (khune) è il centro della vita sociale: ospiti, famiglia allargata, chaai sempre pronto. Pulire casa a fondo prima di Nowruz (khune-tekaani, «scrollare la casa») è un rito antico di rinnovamento primaverile.",
    "khune-tekaani","le grandi pulizie di primavera","Prima di Nowruz si «scrolla» la casa: via il vecchio, dentro la primavera.","خونه‌تکونی"),
  pattern="Essere nel parlato: -am (sono), -i (sei), -e (è), -im, -id, -an. khune-am, khaste-i, khube.",
))

# ---------- Giorno 7 · Mangiare e gusti ----------
LESSONS.append(dict(day=7, date="2026-12-21", topic="Mangiare e gusti",
  titolo="A tavola: cosa ti piace?",
  dialogo=[
    D("Maman","femminile","ghazaa haazere! biyaayin, sofreh pahn-e.","Il cibo è pronto! Venite, la tovaglia è stesa.","غذا حاضره! بیاین، سفره پهنه."),
    D("Francesco","maschile","beh-beh! che ghazaa-ye khoshmaze-i!","Che meraviglia! Che cibo delizioso!","به‌به! چه غذای خوشمزه‌ای!"),
    D("Elham","femminile","ghorme-sabzi dust daari?","Ti piace il ghorme-sabzi?","قرمه‌سبزی دوست داری؟"),
    D("Francesco","maschile","aare, kheyli dust daaram. dastet dard nakone!","Sì, mi piace tantissimo. Grazie per aver cucinato!","آره، خیلی دوست دارم. دستت درد نکنه!"),
    D("Maman","femminile","nooshe jaan! bishtar bokhor, taarof nakon.","Buon appetito! Mangiane ancora, non fare taarof.","نوش جان! بیشتر بخور، تعارف نکن."),
    D("Elham","femminile","man seer shodam, merci. chaai mikhorim?","Io sono sazia, grazie. Beviamo un tè?","من سیر شدم، مرسی. چایی می‌خوریم؟"),
  ],
  scelte=[
    scelta("Maman ha cucinato per te: ringraziala come si deve.",
      D("Maman","femminile","ghazaa chetor bud?","Com'era il cibo?","غذا چطور بود؟"),
      [opzione("kheyli khoshmaze bud, dastetun dard nakone!","Era delizioso, grazie per aver cucinato!",
        "dastetun dard nakone («che la mano non ti faccia male») è IL grazie a chi cucina, con -tun formale per Maman.",
        "خیلی خوشمزه بود، دستتون درد نکنه!",
        D("Maman","femminile","nooshe jaan, aafiyat baashe!","Buon appetito, ti faccia bene!","نوش جان، عافیت باشه!")),
       opzione("merci, khub bud.","Grazie, era buono.",
        "Corretto ma freddo: merci va bene ovunque, ma a tavola dastet dard nakone scalda il cuore di chi cucina.",
        "مرسی، خوب بود.",
        D("Maman","femminile","faghat khub?","Solo buono?","فقط خوب؟")),
       opzione("man seeram.","Sono sazio/a.",
        "seeram = sono sazio: vero, ma senza un complimento suona come un rifiuto. Prima loda, poi fermati.",
        "من سیرم.",
        D("Maman","femminile","ye kam-e dige bokhor!","Mangiane ancora un po'!","یه کم دیگه بخور!"))]),
    scelta("Vuoi dire che il ghorme-sabzi ti piace molto.",
      D("Elham","femminile","ghorme-sabzi dust daari?","Ti piace il ghorme-sabzi?","قرمه‌سبزی دوست داری؟"),
      [opzione("aare, kheyli dust daaram.","Sì, mi piace molto.",
        "dust daaram = mi piace/amo (letteralmente «ho come amico»). Con kheyli = molto.",
        "آره، خیلی دوست دارم.",
        D("Elham","femminile","manam! ghazaa-ye mored-e alaaqame.","Anche a me! È il mio piatto preferito.","منم! غذای مورد علاقمه.")),
       opzione("aare, man ghorme-sabzi mikhoram.","Sì, mangio ghorme-sabzi.",
        "mikhoram = mangio: dici cosa fai, non cosa ti piace. Per i gusti serve dust daaram.",
        "آره، من قرمه‌سبزی می‌خورم.",
        D("Elham","femminile","vali dust daari?","Ma ti piace?","ولی دوست داری؟")),
       opzione("ghorme-sabzi khube.","Il ghorme-sabzi è buono.",
        "Giudizio sul piatto, non sul tuo gusto: khube = è buono. dust daaram = mi piace.",
        "قرمه‌سبزی خوبه.",
        D("Elham","femminile","aare, vali to dust daari?","Sì, ma a te piace?","آره، ولی تو دوست داری؟"))]),
  ],
  frasi=[
    P("ghazaa haazere","il cibo è pronto","haazer = pronto; -e = è. L'annuncio più bello della giornata.","غذا حاضره"),
    P("kheyli khoshmaze-st","è delizioso","khoshmaze = gustoso; -st = è (dopo vocale). Beh-beh! = che meraviglia!","خیلی خوشمزه‌ست"),
    P("dastet dard nakone","grazie per aver cucinato (a un amico)","Letteralmente «che la tua mano non faccia male»: il grazie a chi ha cucinato o aiutato.","دستت درد نکنه",
      variante=V("formale","dastetun dard nakone","دستتون درد نکنه","Con -tun per persone più grandi o formali: Maman, ospiti, suoceri.")),
    P("nooshe jaan!","buon appetito!","Si dice a chi mangia/beve: «che ti nutra l'anima». Risposta: merci!","نوش جان!"),
    P("seer shodam, merci","sono sazio/a, grazie","seer shodam = mi sono saziato. Con merci e un sorriso si rifiuta il bis senza offendere.","سیر شدم، مرسی"),
    P("taarof nakon!","non fare complimenti! (mangia!)","Il taarof è la cortesia rituale persiana: a tavola significa «serviti senza timidezza».","تعارف نکن!"),
  ],
  cultura=cultura("La sofreh, la tovaglia sul pavimento",
    "Tradizionalmente si mangia sulla sofreh, una tovaglia stesa a terra o sul tavolo, tutti insieme, con pane, erbe fresche (sabzi), yogurt e riso profumato di zafferano. Rifiutare il cibo è quasi impossibile: l'ospite viene rimpinzato con amore, e il taarof regola questo balletto di offerte e rifiuti gentili.",
    "sofreh pahn-e","la tovaglia è stesa (si mangia!)","Quando la sofreh è stesa, è ora di sedersi: nessuno resta in piedi.","سفره پهنه"),
  pattern="Piacere: dust daaram (mi piace), dust daari? (ti piace?), dust nadaaram (non mi piace).",
))

# ---------- Giorno 8 · Andare e viaggiare ----------
LESSONS.append(dict(day=8, date="2026-12-22", topic="Andare e viaggiare",
  titolo="In viaggio: dove andiamo?",
  dialogo=[
    D("Francesco","maschile","ta'tilaat kojaa miri?","Dove vai in vacanza?","تعطیلات کجا می‌ری؟"),
    D("Elham","femminile","miraam Shiraaz. safar ro kheyli dust daaram.","Vado a Shiraz. Amo viaggiare.","می‌رم شیراز. سفر رو خیلی دوست دارم."),
    D("Francesco","maschile","Shiraaz shahr-e gol o she're! key miri?","Shiraz è la città dei fiori e della poesia! Quando parti?","شیراز شهر گل و شعره! کی می‌ری؟"),
    D("Elham","femminile","fardaa sobh. baa khaanevaade miraam.","Domani mattina. Vado con la famiglia.","فردا صبح. با خانواده می‌رم."),
    D("Francesco","maschile","safar bekheir! khosh begzare.","Buon viaggio! Divertiti.","سفر بخیر! خوش بگذره."),
    D("Elham","femminile","merci! to kojaa miri?","Grazie! Tu dove vai?","مرسی! تو کجا می‌ری؟"),
  ],
  scelte=[
    scelta("Elham parte domani: augurale buon viaggio.",
      D("Elham","femminile","fardaa miraam Shiraaz.","Domani vado a Shiraz.","فردا می‌رم شیراز."),
      [opzione("safar bekheir! khosh begzare.","Buon viaggio! Divertiti.",
        "safar bekheir è l'augurio classico; khosh begzare = che passi bene/divertiti.",
        "سفر بخیر! خوش بگذره.",
        D("Elham","femminile","merci! baraat aks mifrestam.","Grazie! Ti mando le foto.","مرسی! برات عکس می‌فرستم.")),
       opzione("khodaahaafez.","Arrivederci.",
        "Corretto ma generico: per chi parte in viaggio safar bekheir è l'augurio giusto e caloroso.",
        "خداحافظ.",
        D("Elham","femminile","merci, khodaahaafez!","Grazie, arrivederci!","مرسی، خداحافظ!")),
       opzione("kojaa miri?","Dove vai?",
        "Te l'ha appena detto: Shiraaz. Ascolta prima di chiedere!",
        "کجا می‌ری؟",
        D("Elham","femminile","Shiraaz dige!","A Shiraz, no?!","شیراز دیگه!"))]),
    scelta("Vuoi dire che vai con la famiglia.",
      D("Francesco","maschile","tanhaa miri?","Vai da sola?","تنها می‌ری؟"),
      [opzione("na, baa khaanevaade miraam.","No, vado con la famiglia.",
        "baa = con. miraam = vado (colloquiale; formale miravam).",
        "نه، با خانواده می‌رم.",
        D("Francesco","maschile","che khub! safar bekheir.","Che bello! Buon viaggio.","چه خوب! سفر بخیر.")),
       opzione("na, man dar khaanevaade hastam.","No, sono nella famiglia (formale).",
        "dar... hastam = sono in/dentro: non dice che viaggi con loro. Serve baa (con) + miraam (vado).",
        "نه، من در خانواده هستم.",
        D("Francesco","maschile","baa khaanevaade miri, na?","Vai con la famiglia, no?","با خانواده می‌ری، نه؟")),
       opzione("khaanevaade khube.","La famiglia sta bene.",
        "khube = sta bene/è buona: rispondi a un'altra domanda. Qui: baa khaanevaade miraam.",
        "خانواده خوبه.",
        D("Francesco","maschile","khube, vali tanhaa miri?","Bene, ma vai da sola?","خوبه، ولی تنها می‌ری؟"))]),
  ],
  frasi=[
    P("kojaa miri?","dove vai?","miri = vai (colloquiale). Formale: kojaa miravid?","کجا می‌ری؟",
      variante=V("formale","kojaa miravid?","کجا می‌روید؟","Con shomaa: miravid. Tra amici: miri.")),
    P("miraam Shiraaz","vado a Shiraz","miraam = vado. La destinazione va senza preposizione: miraam Shiraaz, miraam khune.","می‌رم شیراز",
      variante=V("formale","be Shiraaz miravam","به شیراز می‌روم","Formale: be + destinazione + miravam. Colloquiale: miraam + destinazione.")),
    P("safar ro dust daaram","amo viaggiare","safar ro: ro segna l'oggetto amato. dust daaram = mi piace/amo.","سفر رو دوست دارم"),
    P("fardaa sobh miraam","parto domani mattina","fardaa = domani, sobh = mattina. Il verbo va in fondo: ...miraam.","فردا صبح می‌رم"),
    P("safar bekheir!","buon viaggio!","L'augurio per chi parte. Risposta: merci!","سفر بخیر!"),
    P("khosh begzare!","divertiti! (che passi bene)","Si augura per viaggi, feste, vacanze: che il tempo passi dolce.","خوش بگذره!"),
  ],
  cultura=cultura("Shiraz, città dei poeti",
    "Shiraz è la città di Hafez e Saadi, i poeti più amati dai persiani: la gente va alla tomba di Hafez a cercare un verso per il proprio destino (faal-e Hafez). In Persia la poesia non è roba da libri: è in casa, nei giardini, nelle conversazioni.",
    "faal-e Hafez","il responso poetico di Hafez","Si apre il Divan a caso e il verso trovato parla di te: tradizione viva da secoli.","فال حافظ"),
  pattern="Andare (raftan): miraam, miri, mire, mirim, mirid, miran. Passato: raftam, rafti, raft.",
))

# ---------- Giorno 9 · Adesso: cosa stai facendo? ----------
LESSONS.append(dict(day=9, date="2026-12-23", topic="Adesso e azioni",
  titolo="Adesso: cosa stai facendo?",
  dialogo=[
    D("Elham","femminile","Francesco, daari chi-kaar mikoni?","Francesco, cosa stai facendo?","فرانچسکو، داری چی‌کار می‌کنی؟"),
    D("Francesco","maschile","daaram dars mikhunam. to chi?","Sto studiando. E tu?","دارم درس می‌خونم. تو چی؟"),
    D("Elham","femminile","man daaram ghazaa mipazam.","Io sto cucinando.","من دارم غذا می‌پزم."),
    D("Francesco","maschile","beh-beh! chi mipazi?","Che bello! Cosa cucini?","به‌به! چی می‌پزی؟"),
    D("Elham","femminile","ghorme-sabzi. zud biya, ghazaa haazere!","Ghorme-sabzi. Vieni presto, il cibo è pronto!","قرمه‌سبزی. زود بیا، غذا حاضره!"),
    D("Francesco","maschile","daaram miyaam!","Sto arrivando!","دارم میام!"),
  ],
  scelte=[
    scelta("Elham ti chiede cosa stai facendo: stai studiando.",
      D("Elham","femminile","daari chi-kaar mikoni?","Cosa stai facendo?","داری چی‌کار می‌کنی؟"),
      [opzione("daaram dars mikhunam.","Sto studiando.",
        "daaram + verbo in mi- = sto facendo ora: daaram mikhunam. È il progressivo parlato.",
        "دارم درس می‌خونم.",
        D("Elham","femminile","aafarin! man daaram ghazaa mipazam.","Bravo! Io sto cucinando.","آفرین! من دارم غذا می‌پزم.")),
       opzione("man dars mikhunam.","Studio (in generale).",
        "Senza daaram è un'abitudine («studio di solito»). Per «proprio ora» serve daaram mikhunam.",
        "من درس می‌خونم.",
        D("Elham","femminile","alaan daari mikhuni?","Stai studiando adesso?","الان داری می‌خونی؟")),
       opzione("man dars khundam.","Ho studiato.",
        "khundam è passato: hai già finito. Ora, in corso: daaram mikhunam.",
        "من درس خوندم.",
        D("Elham","femminile","khundi? pas biya ghazaa bokhor.","Hai studiato? Allora vieni a mangiare.","خوندی؟ پس بیا غذا بخور."))]),
    scelta("Stai arrivando: dillo a Elham che ti aspetta.",
      D("Elham","femminile","kojaa-i? ghazaa haazere!","Dove sei? Il cibo è pronto!","کجایی؟ غذا حاضره!"),
      [opzione("daaram miyaam!","Sto arrivando!",
        "daaram miyaam = sto venendo ora. miyaam da solo = vengo (in generale/poi).",
        "دارم میام!",
        D("Elham","femminile","zud baash, sard mishe!","Sbrigati, si raffredda!","زود باش، سرد می‌شه!")),
       opzione("man miyaam.","Vengo.",
        "Vero ma senza urgenza: daaram miyaam dice «sono già per strada».",
        "من میام.",
        D("Elham","femminile","key miyaay?","Quando vieni?","کی میای؟")),
       opzione("man oomadam.","Sono arrivato/a.",
        "oomadam = sono arrivato: se fossi già lì non staresti parlando al telefono!",
        "من اومدم.",
        D("Elham","femminile","oomadi? dar baaze, biya tu!","Sei arrivato? La porta è aperta, entra!","اومدی؟ در بازه، بیا تو!"))]),
  ],
  frasi=[
    P("daari chi-kaar mikoni?","cosa stai facendo?","daari + mikoni: progressivo. chi-kaar = che cosa (che lavoro).","داری چی‌کار می‌کنی؟",
      variante=V("formale","daarid che kaar mikonid?","دارید چه کار می‌کنید؟","Formale con shomaa: daarid... mikonid. Tra amici: daari... mikoni.")),
    P("daaram dars mikhunam","sto studiando","dars khundan = studiare (letteralmente leggere la lezione).","دارم درس می‌خونم"),
    P("daaram ghazaa mipazam","sto cucinando","paz- è la radice di pokhtan (cucinare): mipazam = cucino.","دارم غذا می‌پزم"),
    P("alaan khune-am","adesso sono a casa","alaan = adesso/ora. Utile in ogni telefonata.","الان خونه‌ام"),
    P("daaram miyaam","sto arrivando","La frase più detta al telefono in Persia, anche se sei ancora a casa...","دارم میام"),
    P("zud biya!","vieni presto! / sbrigati!","zud = presto/veloce; biya = vieni (imperativo colloquiale).","زود بیا!"),
  ],
  cultura=cultura("Il tempo persiano scorre a tavola",
    "«Daaram miyaam» (sto arrivando) può voler dire tra cinque minuti o tra un'ora: il tempo sociale persiano è elastico, soprattutto se c'è un invito a mangiare. L'importante è arrivare con appetito e restare a lungo: la serata finisce con chaai, frutta e racconti.",
    "daaram miyaam","sto arrivando (con calma persiana)","Detto con un sorriso: l'ospite arriva quando arriva, la sofreh aspetta.","دارم میام"),
  pattern="Progressivo parlato: daaram/daari/daare + verbo in mi-. daaram mikhunam = sto studiando ora.",
))

# ---------- Giorno 10 · Ieri e domani ----------
LESSONS.append(dict(day=10, date="2026-12-24", topic="Ieri e domani",
  titolo="Ieri, oggi, domani",
  dialogo=[
    D("Francesco","maschile","diruz kojaa budi?","Dove eri ieri?","دیروز کجا بودی؟"),
    D("Elham","femminile","diruz khune budam. ghazaa pokhtam.","Ieri ero a casa. Ho cucinato.","دیروز خونه بودم. غذا پختم."),
    D("Francesco","maschile","man diruz baa dustam birun raftam.","Io ieri sono uscito con il mio amico.","من دیروز با دوستم بیرون رفتم."),
    D("Elham","femminile","khosh gozasht?","Ti sei divertito?","خوش گذشت؟"),
    D("Francesco","maschile","aare, kheyli! fardaa chi-kaar mikoni?","Sì, molto! Domani cosa fai?","آره، خیلی! فردا چی‌کار می‌کنی؟"),
    D("Elham","femminile","fardaa miraam bazaar. miyaay?","Domani vado al bazaar. Vieni?","فردا می‌رم بازار. میای؟"),
  ],
  scelte=[
    scelta("Francesco chiede dove eri ieri: eri a casa.",
      D("Francesco","maschile","diruz kojaa budi?","Dove eri ieri?","دیروز کجا بودی؟"),
      [opzione("diruz khune budam.","Ieri ero a casa.",
        "budam = ero (passato di essere). diruz = ieri: la coppia perfetta.",
        "دیروز خونه بودم.",
        D("Francesco","maschile","man birun raftam.","Io sono uscito.","من بیرون رفتم.")),
       opzione("emruz khune-am.","Oggi sono a casa.",
        "emruz = oggi, khune-am = sono: presente. Per ieri serve diruz... budam.",
        "امروز خونه‌ام.",
        D("Francesco","maschile","diruz ro migam!","Parlo di ieri!","دیروز رو می‌گم!")),
       opzione("fardaa khune-am.","Domani sono a casa.",
        "fardaa = domani: sei un giorno avanti. Ieri = diruz, ero = budam.",
        "فردا خونه‌ام.",
        D("Francesco","maschile","fardaa na, diruz!","Non domani, ieri!","فردا نه، دیروز!"))]),
    scelta("Vuoi invitare Francesco al bazaar domani.",
      D("Francesco","maschile","fardaa chi-kaar mikoni?","Domani cosa fai?","فردا چی‌کار می‌کنی؟"),
      [opzione("fardaa miraam bazaar. miyaay?","Domani vado al bazaar. Vieni?",
        "miraam = vado; miyaay? = vieni? L'invito più semplice e diretto.",
        "فردا می‌رم بازار. میای؟",
        D("Francesco","maschile","aare, miyaam! che saa'ati?","Sì, vengo! A che ora?","آره، میام! چه ساعتی؟")),
       opzione("diruz bazaar raftam.","Ieri sono andata al bazaar.",
        "raftam = sono andata (passato): racconti ieri, non inviti per domani.",
        "دیروز بازار رفتم.",
        D("Francesco","maschile","fardaa chi?","E domani?","فردا چی؟")),
       opzione("bazaar khube.","Il bazaar è bello.",
        "Vero, ma non è un invito: miraam bazaar, miyaay? fa tutto il lavoro.",
        "بازار خوبه.",
        D("Francesco","maschile","aare khube. miri?","Sì è bello. Ci vai?","آره خوبه. می‌ری؟"))]),
  ],
  frasi=[
    P("diruz khune budam","ieri ero a casa","budam = ero. diruz (ieri), emruz (oggi), fardaa (domani): tre parole, tre tempi.","دیروز خونه بودم"),
    P("ghazaa pokhtam","ho cucinato","pokhtam = ho cucinato (passato di pokhtan). Presente: mipazam.","غذا پختم"),
    P("baa dustam birun raftam","sono uscito/a con il mio amico","birun raftan = uscire. baa dustam = con il mio amico/a.","با دوستم بیرون رفتم"),
    P("khosh gozasht?","ti sei divertito/a?","Letteralmente «è passato bene?»: la domanda dopo ogni uscita o viaggio.","خوش گذشت؟"),
    P("fardaa miraam bazaar","domani vado al bazaar","Il futuro parlato è il presente + fardaa: miraam = vado/andrò.","فردا می‌رم بازار"),
    P("che saa'ati?","a che ora?","saa'at = ora/orologio. Risposta: saa'at-e dah = alle dieci.","چه ساعتی؟"),
  ],
  cultura=cultura("Il bazaar, città nella città",
    "Il bazaar tradizionale è un labirinto coperto di vicoli, cupole e luce filtrata: spezie, tappeti, rame, dolci. Non è solo shopping, è vita sociale da secoli: ci si incontra, si beve chaai, si trattano prezzi e notizie. Il Grande Bazaar di Teheran è uno dei più antichi del mondo.",
    "bazaar-e bozorg","il Grande Bazaar","Cuore commerciale e sociale della città da secoli.","بازار بزرگ"),
  pattern="Passato: raftam (andai), khordam (mangiai), budam (ero), pokhtam (cucinai). diruz/emruz/fardaa.",
))

# ---------- Giorno 11 · Nowruz e feste persiane ----------
LESSONS.append(dict(day=11, date="2026-12-25", topic="Nowruz e feste",
  titolo="Nowruz: il Capodanno persiano",
  dialogo=[
    D("Elham","femminile","nowruz mobarak! saal-e no mobarak!","Buon Nowruz! Buon anno nuovo!","نوروز مبارک! سال نو مبارک!"),
    D("Francesco","maschile","nowruz-e to ham mobarak! haft-sin chidi?","Buon Nowruz anche a te! Hai preparato l'haft-sin?","نوروز تو هم مبارک! هفت‌سین چیدی؟"),
    D("Elham","femminile","aare! sib, sabze, sekke... hame chiz haazere.","Sì! Mela, germogli, monete... tutto è pronto.","آره! سیب، سبزه، سکه... همه چیز حاضره."),
    D("Francesco","maschile","man baraat kaadu gereftam.","Ti ho preso un regalo.","من برات کادو گرفتم."),
    D("Elham","femminile","vaay, merci! cheraa zahmat keshidi?","Oh, grazie! Perché ti sei disturbato?","وای، مرسی! چرا زحمت کشیدی؟"),
    D("Francesco","maschile","qaabeli nadaare. saal-e khubi daashte baashi!","È poca cosa. Che tu abbia un buon anno!","قابلی نداره. سال خوبی داشته باشی!"),
  ],
  scelte=[
    scelta("È Nowruz: fai gli auguri a Elham.",
      D("Elham","femminile","salaam! emruz che ruzi-e?","Ciao! Che giorno è oggi?","سلام! امروز چه روزیه؟"),
      [opzione("nowruz mobarak! saal-e no mobarak!","Buon Nowruz! Buon anno nuovo!",
        "mobarak = benedetto/felice: nowruz mobarak è l'augurio di Capodanno persiano.",
        "نوروز مبارک! سال نو مبارک!",
        D("Elham","femminile","nowruz-e to ham mobarak!","Buon Nowruz anche a te!","نوروز تو هم مبارک!")),
       opzione("tavalodet mobarak!","Buon compleanno!",
        "tavalod = nascita: è per i compleanni. Per l'anno nuovo: saal-e no mobarak.",
        "تولدت مبارک!",
        D("Elham","femminile","tavalodam nist, nowruze!","Non è il mio compleanno, è Nowruz!","تولدم نیست، نوروزه!")),
       opzione("safar bekheir!","Buon viaggio!",
        "Per chi parte, non per l'anno nuovo: nowruz mobarak!",
        "سفر بخیر!",
        D("Elham","femminile","safar nemiram, nowruze!","Non parto, è Nowruz!","سفر نمی‌رم، نوروزه!"))]),
    scelta("Francesco ti ha fatto un regalo: ringrazia con taarof.",
      D("Francesco","maschile","in kaadu baraaye to-st.","Questo regalo è per te.","این کادو برای توست."),
      [opzione("vaay merci! cheraa zahmat keshidi?","Oh grazie! Perché ti sei disturbato?",
        "cheraa zahmat keshidi? («perché hai faticato?») è il grazie-taarof per i regali: umile e caloroso.",
        "وای مرسی! چرا زحمت کشیدی؟",
        D("Francesco","maschile","qaabeli nadaare!","È poca cosa!","قابلی نداره!")),
       opzione("merci. chande?","Grazie. Quanto costa?",
        "Chiedere il prezzo di un regalo rompe la magia: il taarof vuole cheraa zahmat keshidi?",
        "مرسی. چنده؟",
        D("Francesco","maschile","kaadu-e, gheymat nadaare!","È un regalo, non ha prezzo!","کادوئه، قیمت نداره!")),
       opzione("na, nemikhaam.","No, non lo voglio.",
        "Rifiutare secco un regalo ferisce: si accetta con gioia e un po' di taarof.",
        "نه، نمی‌خوام.",
        D("Francesco","maschile","begir, baraaye to-st!","Prendilo, è per te!","بگیر، برای توست!"))]),
  ],
  frasi=[
    P("nowruz mobarak!","buon Nowruz! (Capodanno persiano)","Nowruz = «giorno nuovo», equinozio di primavera, festa di 3000 anni.","نوروز مبارک!"),
    P("saal-e no mobarak!","buon anno nuovo!","saal = anno, no = nuovo. L'augurio completo di Nowruz.","سال نو مبارک!"),
    P("haft-sin chidam","ho preparato l'haft-sin","Sette oggetti con la lettera sin sulla tavola: sib (mela), sabze (germogli), sekke (monete)...","هفت‌سین چیدم"),
    P("baraat kaadu gereftam","ti ho preso un regalo","baraat = per te (colloquiale). kaadu gereftan = comprare un regalo.","برات کادو گرفتم",
      variante=V("formale","baraaye shomaa kaadu gereftam","برای شما کادو گرفتم","Formale: baraaye shomaa. Tra amici: baraat.")),
    P("cheraa zahmat keshidi?","perché ti sei disturbato? (grazie!)","Il grazie-taarof per regali e favori: riconosce la fatica dell'altro.","چرا زحمت کشیدی؟"),
    P("qaabeli nadaare","è poca cosa (prego)","Risposta umile a un grazie: «non vale niente». Puro taarof.","قابلی نداره"),
  ],
  cultura=cultura("Nowruz, la festa più antica",
    "Nowruz, il Capodanno persiano all'equinozio di primavera, si festeggia da oltre tremila anni, da prima di ogni religione attuale della regione: haft-sin sulla tavola, visite ai parenti, eydi (soldi nuovi in regalo ai bambini), e il Sizdah Bedar, il tredicesimo giorno passato all'aperto tra picnic e giochi. È la Persia che si rinnova con la natura.",
    "sizdah bedar","il tredicesimo giorno all'aperto","Picnic, giochi e germogli affidati all'acqua corrente: fine delle feste di Nowruz.","سیزده‌بدر"),
  pattern="Auguri con mobarak: nowruz mobarak, tavalodet mobarak (compleanno), saal-e no mobarak.",
))

# ---------- Giorno 12 · Devo / non devo (baayad) ----------
LESSONS.append(dict(day=12, date="2026-12-26", topic="Devo e non devo",
  titolo="Devo studiare, ma voglio uscire",
  dialogo=[
    D("Francesco","maschile","emruz baayad dars bekhunam, chon fardaa emtehaan daaram.","Oggi devo studiare, perché domani ho un esame.","امروز باید درس بخونم، چون فردا امتحان دارم."),
    D("Elham","femminile","manam baayad kaar konam. vali delam mikhaad birun beram.","Anch'io devo lavorare. Ma ho voglia di uscire.","منم باید کار کنم. ولی دلم می‌خواد بیرون برم."),
    D("Francesco","maschile","nabayad dir bekhaabim, chon sobh zud baayad bidar shim.","Non dobbiamo dormire tardi, perché la mattina dobbiamo svegliarci presto.","نباید دیر بخوابیم، چون صبح زود باید بیدار شیم."),
    D("Elham","femminile","pas emshab khune mimunim, chaai mikhorim.","Allora stasera restiamo a casa, beviamo un tè.","پس امشب خونه می‌مونیم، چایی می‌خوریم."),
    D("Francesco","maschile","aare. baayad zud bekhaabam.","Sì. Devo dormire presto.","آره. باید زود بخوابم."),
    D("Elham","femminile","manam. shab bekheir!","Anch'io. Buonanotte!","منم. شب بخیر!"),
  ],
  scelte=[
    scelta("Domani hai un esame: spiega perché devi studiare.",
      D("Elham","femminile","emruz chi-kaar mikoni?","Oggi cosa fai?","امروز چی‌کار می‌کنی؟"),
      [opzione("baayad dars bekhunam, chon fardaa emtehaan daaram.","Devo studiare, perché domani ho un esame.",
        "baayad + congiuntivo (bekhunam) = devo; chon = perché, introduce il motivo.",
        "باید درس بخونم، چون فردا امتحان دارم.",
        D("Elham","femminile","movafagh baashi!","In bocca al lupo!","موفق باشی!")),
       opzione("man dars mikhunam.","Studio.",
        "Vero ma senza dovere né motivo: baayad... chon... dice perché non hai scelta.",
        "من درس می‌خونم.",
        D("Elham","femminile","cheraa?","Perché?","چرا؟")),
       opzione("mikhaam dars bekhunam.","Voglio studiare.",
        "mikhaam = voglio: desiderio, non obbligo. Con l'esame domani è baayad, devo.",
        "می‌خوام درس بخونم.",
        D("Elham","femminile","mikhaay yaa baayad?","Vuoi o devi?","می‌خوای یا باید؟"))]),
    scelta("È tardi e domani ti svegli presto: cosa non devi fare?",
      D("Francesco","maschile","emshab film bebinim?","Stasera guardiamo un film?","امشب فیلم ببینیم؟"),
      [opzione("nabayad dir bekhaabim.","Non dobbiamo dormire tardi.",
        "nabayad = non si deve (divieto/consiglio forte) + congiuntivo bekhaabim.",
        "نباید دیر بخوابیم.",
        D("Francesco","maschile","doroste. shab bekheir!","Giusto. Buonanotte!","درسته. شب بخیر!")),
       opzione("nemikhaam bekhaabam.","Non voglio dormire.",
        "nemikhaam = non voglio: è un desiderio, non la regola. nabayad = non dobbiamo.",
        "نمی‌خوام بخوابم.",
        D("Francesco","maschile","vali baayad bekhaabim!","Ma dobbiamo dormire!","ولی باید بخوابیم!")),
       opzione("man khaabam miyaad.","Ho sonno.",
        "khaabam miyaad = mi viene sonno: descrivi te, non la regola per entrambi.",
        "من خوابم میاد.",
        D("Francesco","maschile","manam khaabam miyaad.","Anch'io ho sonno.","منم خوابم میاد."))]),
  ],
  frasi=[
    P("baayad dars bekhunam","devo studiare","baayad + congiuntivo: bekhunam (che io legga/studi). Il dovere persiano in una mossa.","باید درس بخونم"),
    P("chon fardaa emtehaan daaram","perché domani ho un esame","chon = perché (motivo). emtehaan = esame, daaram = ho.","چون فردا امتحان دارم"),
    P("nabayad dir bekhaabim","non dobbiamo dormire tardi","nabayad = non si deve. bekhaabim = che dormiamo (noi).","نباید دیر بخوابیم"),
    P("delam mikhaad birun beram","ho voglia di uscire","delam mikhaad = il mio cuore vuole: più caldo di mikhaam (voglio).","دلم می‌خواد بیرون برم"),
    P("baayad zud bidar sham","devo svegliarmi presto","bidar shodan = svegliarsi; sham = che io diventi/mi svegli.","باید زود بیدار شم",
      variante=V("formale","baayad zud bidar shavam","باید زود بیدار شوم","Formale: shavam. Colloquiale: sham. Stesso congiuntivo, due registri.")),
    P("movafagh baashi!","in bocca al lupo!","L'augurio per esami e imprese: «che tu abbia successo».","موفق باشی!"),
  ],
  cultura=cultura("Taarof: l'arte di dire e non dire",
    "Il taarof è il codice di cortesia persiano: offrire tre volte, rifiutare due, ringraziare per la fatica altrui. Non è ipocrisia, è una danza sociale che protegge la faccia di tutti. Capirlo è capire metà delle conversazioni persiane: «qaabeli nadaare», «cheraa zahmat keshidi?», «taarof nakon!» sono le sue mosse classiche.",
    "taarof nakon","non fare complimenti (sii diretto)","Detto a tavola o tra amici: basta cortesia, servi pure.","تعارف نکن"),
  pattern="baayad/nabayad + congiuntivo: baayad beram (devo andare), nabayad bekhori (non devi mangiare). chon = perché.",
))

# ---------- Giorno 13 · Voglio e progetti ----------
LESSONS.append(dict(day=13, date="2026-12-27", topic="Voglio e progetti",
  titolo="Voglio, non voglio, dipende",
  dialogo=[
    D("Elham","femminile","emshab chi mikhaay bokhori?","Stasera cosa vuoi mangiare?","امشب چی می‌خوای بخوری؟"),
    D("Francesco","maschile","delam ghazaa-ye iraani mikhaad. to chi?","Ho voglia di cibo persiano. E tu?","دلم غذای ایرانی می‌خواد. تو چی؟"),
    D("Elham","femminile","man mikhaam ghazaa bepazam. nemikhaam birun beram.","Voglio cucinare io. Non voglio uscire.","من می‌خوام غذا بپزم. نمی‌خوام بیرون برم."),
    D("Francesco","maschile","khube! man komak mikonam. chi bekharim?","Bene! Ti aiuto. Cosa compriamo?","خوبه! من کمک می‌کنم. چی بخریم؟"),
    D("Elham","femminile","berenj o morgh. baayad berim bazaar.","Riso e pollo. Dobbiamo andare al bazaar.","برنج و مرغ. باید بریم بازار."),
    D("Francesco","maschile","berim! man aamaade-am.","Andiamo! Sono pronto.","بریم! من آماده‌ام."),
  ],
  scelte=[
    scelta("Elham chiede cosa vuoi mangiare stasera.",
      D("Elham","femminile","emshab chi mikhaay bokhori?","Stasera cosa vuoi mangiare?","امشب چی می‌خوای بخوری؟"),
      [opzione("delam ghazaa-ye iraani mikhaad.","Ho voglia di cibo persiano.",
        "delam mikhaad = ho voglia (il cuore vuole): perfetto per desideri e appetiti.",
        "دلم غذای ایرانی می‌خواد.",
        D("Elham","femminile","manam! ghorme-sabzi bepazam?","Anch'io! Cucino ghorme-sabzi?","منم! قرمه‌سبزی بپزم؟")),
       opzione("man ghazaa mikhoram.","Mangio cibo.",
        "mikhoram = mangio (abitudine/ora): non esprime il desiderio. mikhaam/delam mikhaad sì.",
        "من غذا می‌خورم.",
        D("Elham","femminile","chi mikhaay bokhori?","Cosa vuoi mangiare?","چی می‌خوای بخوری؟")),
       opzione("baayad ghazaa bokhoram.","Devo mangiare.",
        "baayad = devo: suona come un obbligo medico. A cena si dice delam mikhaad.",
        "باید غذا بخورم.",
        D("Elham","femminile","baayad? delat chi mikhaad?","Devi? Di cosa hai voglia?","باید؟ دلت چی می‌خواد؟"))]),
    scelta("Non vuoi uscire stasera: dillo con garbo.",
      D("Francesco","maschile","emshab birun berim?","Stasera usciamo?","امشب بیرون بریم؟"),
      [opzione("nemikhaam birun beram, khaste-am. khune bemunim?","Non voglio uscire, sono stanca. Restiamo a casa?",
        "nemikhaam + congiuntivo beram, con motivo (khaste-am) e alternativa: rifiuto gentile perfetto.",
        "نمی‌خوام بیرون برم، خسته‌ام. خونه بمونیم؟",
        D("Francesco","maschile","aare, chaai mikhorim o film mibinim.","Sì, beviamo un tè e guardiamo un film.","آره، چایی می‌خوریم و فیلم می‌بینیم.")),
       opzione("na.","No.",
        "Secco: in persiano un no nudo suona duro. Aggiungi motivo e alternativa, come nel taarof.",
        "نه.",
        D("Francesco","maschile","cheraa?","Perché?","چرا؟")),
       opzione("nabayad birun berim.","Non dobbiamo uscire.",
        "nabayad = è vietato/non si deve: troppo forte per una preferenza. nemikhaam è il tuo desiderio.",
        "نباید بیرون بریم.",
        D("Francesco","maschile","nabayad? cheraa?","Non dobbiamo? Perché?","نباید؟ چرا؟"))]),
  ],
  frasi=[
    P("mikhaam ghazaa bepazam","voglio cucinare","mikhaam + congiuntivo bepazam. Formale: mikhaaham... bepazam.","می‌خوام غذا بپزم",
      variante=V("formale","mikhaaham ghazaa bepazam","می‌خواهم غذا بپزم","Formale: mikhaaham. Colloquiale: mikhaam. Il congiuntivo dopo non cambia.")),
    P("nemikhaam birun beram","non voglio uscire","nemikhaam = non voglio (ne- nega). beram = che io vada.","نمی‌خوام بیرون برم"),
    P("delam chaai mikhaad","ho voglia di un tè","delam mikhaad + cosa: il desiderio del cuore, più dolce di mikhaam.","دلم چایی می‌خواد"),
    P("chi bekharim?","cosa compriamo?","bekharim = che compriamo (congiuntivo noi). Da kharidan, comprare.","چی بخریم؟"),
    P("man komak mikonam","ti aiuto / aiuto io","komak kardan = aiutare. komak mikhaay? = vuoi una mano?","من کمک می‌کنم"),
    P("aamaade-am, berim!","sono pronto/a, andiamo!","aamaade = pronto; berim = andiamo (congiuntivo noi di raftan).","آماده‌ام، بریم!"),
  ],
  cultura=cultura("La sofreh e il riso zafferano",
    "Il riso persiano (chelow) con crosta dorata tahdig è un'arte: chicchi lunghi e separati, zafferano vero, burro. Il tahdig croccante si contende a tavola come un premio. E il pane appena sfornato del forno di quartiere (naanvaai) si compra ogni giorno, caldo tra le mani.",
    "tahdig","la crosta dorata del riso","Il pezzo più ambito della pentola: croccante, dorato, conteso.","ته‌دیگ"),
  pattern="Volere: mikhaam/nemikhaam + congiuntivo. delam mikhaad = ho voglia. berim/bekharim/bepazam.",
))

# ---------- Giorno 14 · Ospiti, tempo e umore ----------
LESSONS.append(dict(day=14, date="2026-12-28", topic="Ospiti e tempo",
  titolo="Ospiti, pioggia e chaai",
  dialogo=[
    D("Elham","femminile","salaam! che khabar?","Ciao! Che si dice?","سلام! چه خبر؟"),
    D("Francesco","maschile","hichi, khabari nist. havaa abri-e, delam gerefte.","Niente, nessuna novità. È nuvoloso, sono giù di morale.","هیچی، خبری نیست. هوا ابریه، دلم گرفته."),
    D("Elham","femminile","emshab mehmun daaram. to ham biya!","Stasera ho ospiti. Vieni anche tu!","امشب مهمون دارم. تو هم بیا!"),
    D("Francesco","maschile","merci! chi biyaaram? shirini bekharam?","Grazie! Cosa porto? Compro dei dolci?","مرسی! چی بیارم؟ شیرینی بخرم؟"),
    D("Elham","femminile","hich chiz laazem nist, khodet biya. vali shirini khube!","Non serve niente, vieni tu. Ma i dolci vanno bene!","هیچ چیز لازم نیست، خودت بیا. ولی شیرینی خوبه!"),
    D("Francesco","maschile","haatman miyaam. saa'at-e chand?","Vengo di sicuro. A che ora?","حتماً میام. ساعت چند؟"),
  ],
  scelte=[
    scelta("Elham ti invita: chiedi cosa portare, da bravo ospite.",
      D("Elham","femminile","emshab mehmun daaram, to ham biya!","Stasera ho ospiti, vieni anche tu!","امشب مهمون دارم، تو هم بیا!"),
      [opzione("merci! chi biyaaram? shirini bekharam?","Grazie! Cosa porto? Compro dei dolci?",
        "L'ospite persiano non arriva a mani vuote: shirini (dolci) o gol (fiori) sono la mossa giusta.",
        "مرسی! چی بیارم؟ شیرینی بخرم؟",
        D("Elham","femminile","hich chiz laazem nist... vali shirini khube!","Non serve niente... ma i dolci vanno bene!","هیچ چیز لازم نیست... ولی شیرینی خوبه!")),
       opzione("khub, miyaam.","Va bene, vengo.",
        "Corretto ma spoglio: un grazie e un «cosa porto?» fanno la differenza nell'ospitalità persiana.",
        "خوب، میام.",
        D("Elham","femminile","montazeretam!","Ti aspetto!","منتظرتم!")),
       opzione("nemikhaam biyaam.","Non voglio venire.",
        "Rifiuto secco a un invito: se proprio non puoi, motivo + dispiacere + prossima volta.",
        "نمی‌خوام بیام.",
        D("Elham","femminile","cheraa? delam mikhaad biyaay.","Perché? Mi farebbe piacere che venissi.","چرا؟ دلم می‌خواد بیای."))]),
    scelta("È nuvoloso e sei giù: dillo a Elham.",
      D("Elham","femminile","chetori emruz?","Come stai oggi?","چطوری امروز؟"),
      [opzione("havaa abri-e, delam gerefte.","È nuvoloso, sono giù di morale.",
        "delam gerefte = il cuore si è stretto: la malinconia persiana in due parole.",
        "هوا ابریه، دلم گرفته.",
        D("Elham","femminile","biya chaai bokhorim, delat baaz mishe.","Vieni a bere un tè, ti si apre il cuore.","بیا چایی بخوریم، دلت باز می‌شه.")),
       opzione("man naraahatam.","Sono triste/arrabbiato.",
        "naraahat = triste o contrariato: vero, ma delam gerefte è più poetico e preciso per la malinconia.",
        "من ناراحتم.",
        D("Elham","femminile","cheraa naraahati?","Perché sei triste?","چرا ناراحتی؟")),
       opzione("havaa khube.","Il tempo è bello.",
        "Ma è nuvoloso! havaa abri-e = è nuvoloso; havaa khube = tempo bello.",
        "هوا خوبه.",
        D("Elham","femminile","abri-e ke!","Ma è nuvoloso!","ابریه که!"))]),
  ],
  frasi=[
    P("hichi, khabari nist","niente, nessuna novità","La risposta classica a che khabar? quando non succede niente.","هیچی، خبری نیست"),
    P("havaa abri-e","è nuvoloso","havaa = tempo/aria; abri = nuvoloso; -e = è.","هوا ابریه"),
    P("delam gerefte","sono giù di morale","Letteralmente «il cuore mi si è stretto»: malinconia in persiano.","دلم گرفته"),
    P("emshab mehmun daaram","stasera ho ospiti","mehmun = ospite (colloquiale; formale mehmaan). daaram = ho.","امشب مهمون دارم",
      variante=V("formale","emshab mehmaan daaram","امشب مهمان دارم","Formale: mehmaan. Colloquiale: mehmun. L'ospite resta sacro in entrambi.")),
    P("chi biyaaram?","cosa porto?","biyaaram = che io porti. La domanda dell'ospite educato.","چی بیارم؟"),
    P("hich chiz laazem nist","non serve niente","La risposta-taarof di chi invita: tu vieni, basta. (I dolci però piacciono sempre.)","هیچ چیز لازم نیست"),
  ],
  cultura=cultura("Yalda, la notte più lunga",
    "Shab-e Yalda, il solstizio d'inverno, è la notte più lunga dell'anno: famiglie riunite fino a tardi con melograno, anguria, frutta secca e poesie di Hafez lette ad alta voce, per vegliare insieme finché la luce non ricomincia a crescere. Una festa persiana antichissima, di luce contro il buio.",
    "shab-e yaldaa","la notte di Yalda","Melograno, anguria e Hafez nella notte più lunga dell'anno.","شب یلدا"),
  pattern="Umore col cuore (del): delam gerefte (giù), delam mikhaad (ho voglia), delat baaz mishe (ti rasserena).",
))

# ---------- carte curate dal backup JSON (corrette, tradotte) ----------
# (finglish, italiano, nota, tts_fa, registro, variante_formale o None)
CARDS = [
 ("chetori?","come stai? (amico)","Colloquiale con to (tu).","چطوری؟","colloquiale",("chetor hastid?","چطور هستید؟","Formale con shomaa: chetor hastid?")),
 ("shomaa chetorid?","come sta? (formale)","shomaa = Lei/voi: rispetto e cortesia.","شما چطورید؟","formale",("chetori?","چطوری؟","Tra amici: chetori?")),
 ("merci","grazie (quotidiano)","Il grazie di tutti i giorni, dal francese.","مرسی","colloquiale",("mamnunam","ممنونم","Più formale/grato: mamnunam. Sepaas è letterario.")),
 ("mamnunam","grazie mille (formale)","Più caldo e formale di merci.","ممنونم","formale",("merci","مرسی","Quotidiano tra amici: merci.")),
 ("lotfan","per favore","Con ogni richiesta gentile.","لطفاً","entrambi",None),
 ("bebakhshid","scusi / scusa","Per attirare attenzione o chiedere scusa.","ببخشید","entrambi",None),
 ("khosh oomadi","benvenuto/a (amico)","Accoglienza calda, colloquiale.","خوش اومدی","colloquiale",("khosh aamadid","خوش آمدید","Formale: khosh aamadid.")),
 ("khoshbakhtam","piacere di conoscerti","Alla presentazione, con sorriso.","خوشبختم","entrambi",None),
 ("esmet chie?","come ti chiami?","Colloquiale. Formale: esmetun chie?","اسمت چیه؟","colloquiale",("esmetun chie?","اسمتون چیه؟","Formale: esmetun (il suo nome).")),
 ("man az Italiaa-am","sono italiano/a (vengo dall'Italia)","az = da/di provenienza.","من از ایتالیام","colloquiale",None),
 ("chaai mikhori?","bevi un tè?","Il chaai si «mangia» (khordan) in persiano.","چایی می‌خوری؟","colloquiale",("chaai mikhorid?","چایی می‌خورید؟","Formale: mikhorid.")),
 ("ghazaa khordi?","hai mangiato?","Domanda d'affetto: in Persia chiedere del cibo è prendersi cura.","غذا خوردی؟","colloquiale",None),
 ("sobhune","colazione","sobh = mattina. sobhune khordan = fare colazione.","صبحونه","colloquiale",("sobhaane","صبحانه","Formale/scritto: sobhaane.")),
 ("shirini","dolci / pasticcini","Da portare quando sei ospite.","شیرینی","entrambi",None),
 ("gol","fiore / fiori","gol aavardam = ho portato fiori.","گل","entrambi",None),
 ("kaadu","regalo","kaadu gereftam = ho ricevuto un regalo.","کادو","entrambi",None),
 ("mehmun","ospite","L'ospite è sacro: mehmun habib-e khodaast, l'ospite è amico di Dio (detto popolare).","مهمون","colloquiale",("mehmaan","مهمان","Formale: mehmaan.")),
 ("khune","casa","Colloquiale di khaane.","خونه","colloquiale",("khaane","خانه","Formale/scritto: khaane.")),
 ("khaanevaade","famiglia","Il centro della vita persiana.","خانواده","entrambi",None),
 ("maaman","mamma","Affettuoso; maadar è formale.","مامان","colloquiale",("maadar","مادر","Formale: maadar.")),
 ("baabaa","papà","Affettuoso; pedar è formale.","بابا","colloquiale",("pedar","پدر","Formale: pedar.")),
 ("dust","amico/a","dustam = il mio amico/a.","دوست","entrambi",None),
 ("dust daaram","mi piace / amo","Letteralmente «ho come amico».","دوست دارم","entrambi",None),
 ("delam mikhaad","ho voglia","Il cuore vuole: desideri e appetiti.","دلم می‌خواد","colloquiale",None),
 ("mikhaam","voglio","Colloquiale di mikhaaham.","می‌خوام","colloquiale",("mikhaaham","می‌خواهم","Formale: mikhaaham.")),
 ("nemikhaam","non voglio","ne- nega: nemikhaam beram = non voglio andare.","نمی‌خوام","colloquiale",None),
 ("baayad beram","devo andare","baayad + congiuntivo beram.","باید برم","colloquiale",("baayad beravam","باید بروم","Formale: beravam.")),
 ("nabayad","non si deve / non devi","Divieto o consiglio forte.","نباید","entrambi",None),
 ("chon","perché (motivo)","...chon khaste-am = perché sono stanco.","چون","entrambi",None),
 ("cheraa?","perché?","Domanda. Risposta con chon.","چرا؟","entrambi",None),
 ("alaan","adesso / ora","alaan khune-am = ora sono a casa.","الان","entrambi",None),
 ("emruz","oggi","em = questo + ruz = giorno.","امروز","entrambi",None),
 ("diruz","ieri","diruz raftam = ieri sono andato.","دیروز","entrambi",None),
 ("fardaa","domani","fardaa miraam = domani vado.","فردا","entrambi",None),
 ("emshab","stasera / stanotte","em + shab (notte).","امشب","entrambi",None),
 ("sobh bekheir","buongiorno (mattina)","bekheir = in bene: augurio del mattino.","صبح بخیر","entrambi",None),
 ("shab bekheir","buonanotte","Prima di dormire o salutando la sera tardi.","شب بخیر","entrambi",None),
 ("khodaahaafez","arrivederci","Letteralmente «Dio ti protegga»: saluto classico.","خداحافظ","entrambi",None),
 ("be salaamati!","alla salute! / cin cin!","Brindisi e augurio di salute.","به سلامتی!","entrambi",None),
 ("nooshe jaan","buon appetito","A chi mangia o beve.","نوش جان","entrambi",None),
 ("dastet dard nakone","grazie (a chi cucina/aiuta)","«Che la mano non ti faccia male».","دستت درد نکنه","colloquiale",("dastetun dard nakone","دستتون درد نکنه","Formale: dastetun.")),
 ("qaabeli nadaare","è poca cosa (prego)","Risposta-taarof a un grazie.","قابلی نداره","colloquiale",None),
 ("taarof nakon","non fare complimenti","A tavola: serviti senza timidezza.","تعارف نکن","colloquiale",None),
 ("zahmat keshidi","ti sei disturbato (grazie)","cheraa zahmat keshidi? = perché ti sei disturbato?","زحمت کشیدی","colloquiale",None),
 ("nowruz mobarak","buon Nowruz","Capodanno persiano, equinozio di primavera.","نوروز مبارک","entrambi",None),
 ("haft-sin","tavola dei sette sin","Sette simboli con la lettera sin per Nowruz.","هفت‌سین","entrambi",None),
 ("shab-e yaldaa","notte di Yalda","Solstizio d'inverno: melograno, anguria, Hafez.","شب یلدا","entrambi",None),
 ("faal-e Hafez","responso di Hafez","Verso a caso dal Divan per il tuo destino.","فال حافظ","entrambi",None),
 ("bazaar","bazaar / mercato coperto","Cuore sociale e commerciale della città.","بازار","entrambi",None),
 ("sofreh","tovaglia (del pasto)","La sofreh stesa = si mangia insieme.","سفره","entrambi",None),
 ("tahdig","crosta dorata del riso","Il pezzo più conteso della pentola.","ته‌دیگ","entrambi",None),
 ("za'feraan","zafferano","L'oro rosso persiano, nel riso e nel chaai.","زعفران","entrambi",None),
 ("anaar","melograno","Frutto di Yalda e simbolo persiano antico.","انار","entrambi",None),
 ("havaa abri-e","è nuvoloso","havaa = tempo; abri = nuvoloso.","هوا ابریه","colloquiale",None),
 ("delam gerefte","sono giù di morale","Il cuore stretto: malinconia.","دلم گرفته","colloquiale",None),
 ("khaste-am","sono stanco/a","khaste + -am (sono).","خسته‌ام","colloquiale",("khaste hastam","خسته هستم","Formale: khaste hastam.")),
 ("gorosne-am","ho fame","gorosne = affamato; -am = sono.","گرسنه‌ام","colloquiale",None),
 ("teshne-am","ho sete","teshne = assetato.","تشنه‌ام","colloquiale",None),
 ("daaram miyaam","sto arrivando","Progressivo: daaram + miyaam.","دارم میام","colloquiale",None),
 ("daari chi-kaar mikoni?","cosa stai facendo?","Progressivo con daari.","داری چی‌کار می‌کنی؟","colloquiale",("daarid che kaar mikonid?","دارید چه کار می‌کنید؟","Formale: daarid... mikonid.")),
 ("zud baash","sbrigati","zud = presto/veloce.","زود باش","colloquiale",None),
 ("aamaade-am","sono pronto/a","aamaade = pronto.","آماده‌ام","colloquiale",None),
 ("movafagh baashi","in bocca al lupo","Per esami e imprese.","موفق باشی","colloquiale",None),
 ("safar bekheir","buon viaggio","Augurio a chi parte.","سفر بخیر","entrambi",None),
 ("khosh begzare","divertiti","Che il tempo passi dolce.","خوش بگذره","colloquiale",None),
]

def quiz_pool(lesson):
    """Serbatoio esercizi legacy generato dalle frasi, con spiegazioni perché A/B/C."""
    frasi = lesson["frasi"]; items = []
    def add(tipo, consegna, risposta, opzioni, spiegazione, tts, accettate=None):
        items.append({"tipo": tipo, "consegna_it": consegna, "risposta": risposta,
                      "opzioni": opzioni, "spiegazione_it": spiegazione,
                      "tts_fa": tts, "voce": "femminile",
                      **({"accettate": accettate} if accettate else {})})
    for i, p in enumerate(frasi):
        others_it = [q["italiano"] for j, q in enumerate(frasi) if j != i][:3]
        others_fa = [q["finglish"] for j, q in enumerate(frasi) if j != i][:3]
        add("choice", f"Cosa significa «{p['finglish']}»?", p["italiano"],
            [p["italiano"]] + others_it, p["nota_it"], p["tts_fa"])
        add("choice", f"Come si dice «{p['italiano']}»?", p["finglish"],
            [p["finglish"]] + others_fa, p["nota_it"], p["tts_fa"])
    # registro: perché A, B o C
    # v2.0: niente quiz sul registro
    p0 = frasi[0]
    words = p0["finglish"].replace("?", "").replace("!", "").split()
    if len(words) >= 3:
        add("order", "Metti le parole in ordine", p0["finglish"].replace("?", "").replace("!", ""),
            words, p0["nota_it"], p0["tts_fa"])
    add("type", f"Traduci: «{frasi[1]['italiano']}»", frasi[1]["finglish"], [],
        frasi[1]["nota_it"], frasi[1]["tts_fa"])
    add("listen_type", "Ascolta e scrivi", frasi[2]["finglish"], [],
        frasi[2]["italiano"] + ". " + frasi[2]["nota_it"], frasi[2]["tts_fa"])
    add("speak", "Dillo ad alta voce", frasi[3]["finglish"], [],
        frasi[3]["italiano"], frasi[3]["tts_fa"])
    # tre slot interni (solo serbatoio, mai mostrati)
    third = max(1, len(items) // 3)
    return {"mattina": items[:third], "pomeriggio": items[third:2*third], "sera": items[2*third:]}

def main():
    seed = json.load(open(SEED, encoding="utf-8"))
    seed["lessons"] = [l for l in seed["lessons"] if l["dayNumber"] < 6]
    new_topics = {L["topic"] for L in LESSONS}
    seed["phrases"] = [p for p in seed["phrases"]
                       if p.get("topic") != "Dalle tue lezioni" and p.get("topic") not in new_topics]
    for L in LESSONS:
        content = {
            "titolo_it": L["titolo"],
            "dialogo": L["dialogo"], "scelte": L["scelte"], "frasi": L["frasi"],
            "pattern": {"testo_it": L["pattern"]},
            "cultura": L["cultura"],
            "quiz": quiz_pool(L),
        }
        seed["lessons"].append({"date": L["date"], "dayNumber": L["day"],
                                "topic": L["topic"], "content": content})
    seed["lessons"].sort(key=lambda l: -l["dayNumber"])
    have = {p["finglish"].lower().strip("!? ") for p in seed["phrases"]}
    added = 0
    for fa, it, nota, tts, registro, var in CARDS:
        if fa.lower().strip("!? ") in have: continue
        card = {"finglish": fa, "italiano": it, "nota_it": nota, "tts_fa": tts,
                "voce": "femminile", "topic": "Dalle tue lezioni",
                "box": 0, "dueDate": f"2026-12-{17 + (added % 12):02d}", "due": False, "seen": 0, "correct": 0,
                "wrong": 0, "reps": 0, "saved": False, "lastSeenDate": ""}
        seed["phrases"].append(card); added += 1
    # frasi delle nuove lezioni anche nel mazzo
    for L in LESSONS:
        for p in L["frasi"]:
            if p["finglish"].lower().strip("!? ") in have: continue
            card = copy.deepcopy(p)
            card.update({"topic": L["topic"], "box": 0, "dueDate": L["date"], "due": False,
                         "seen": 0, "correct": 0, "wrong": 0, "reps": 0,
                         "saved": False, "lastSeenDate": ""})
            seed["phrases"].append(card); added += 1
            have.add(p["finglish"].lower().strip("!? "))
    seed["seedVersion"] = max(5, seed.get("seedVersion", 5))
    seed["exportedAt"] = "2026-12-16"
    hist = {h["date"]: h for h in seed.get("history", [])}
    for L in LESSONS:
        hist[L["date"]] = {"date": L["date"], "dayNumber": L["day"], "slotsDone": 0,
                           "titleIt": L["titolo"], "topic": L["topic"]}
    seed["history"] = sorted(hist.values(), key=lambda h: -h["dayNumber"])
    # pulizia v2.0 (Francesco, note senza registro) prima di salvare
    import migrate_v20
    seed = migrate_v20.walk(seed)
    seed["seedVersion"] = max(5, seed.get("seedVersion", 5))
    with open(SEED, "w", encoding="utf-8") as fh:
        json.dump(seed, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"lessons={len(seed['lessons'])} phrases={len(seed['phrases'])} cards_added={added} seedVersion={seed['seedVersion']}")

if __name__ == "__main__":
    main()
