#!/usr/bin/env python3
"""Giorno 25 (2027-01-08): guarire e riposare, behtaram esteraahat kon,
aggiunta nella run di domenica 2026-12-27 in coda al percorso, senza
spostare date/dayNumber esistenti (progressi intoccabili). Unita' 4
(giorni 22-28, Salute e appuntamenti)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 22 and max(l['dayNumber'] for l in d['lessons']) == 24
frasi = [
 {"finglish":"emruz behtaram, merci.","italiano":"oggi sto meglio, grazie.","nota_it":"Behtaram attacca meglio e sono in una parola parlata: è la risposta breve a chi ti chiede come stai dopo qualche giorno di malattia, con merci che chiude ringraziando per l'interessamento.","tts_fa":"امروز بهترم، مرسی.","voce":"maschile","registro":"informale","nota_registro":"Behtaram e merci sono parlate; behtar hastam dice sto meglio per intero e moteshakkeram è il grazie con il Lei, per esempio con la dottoressa.","variante":{"registro":"formale","finglish":"emruz behtar hastam, moteshakkeram.","tts_fa":"امروز بهتر هستم، متشکرم.","voce":"maschile","italiano":"oggi sto meglio, grazie. (formale)"}},
 {"finglish":"baayad esteraahat koni.","italiano":"devi riposare.","nota_it":"Baayad, si deve, regge il congiuntivo koni, che tu faccia: esteraahat koni è fare riposo, la costruzione con kon- che trasforma un nome in azione, come tanti verbi composti persiani.","tts_fa":"باید استراحت کنی.","voce":"femminile","registro":"informale","nota_registro":"Koni dà del tu; konid è la stessa prescrizione con il Lei, come la direbbe chi ti visita e non conosci.","variante":{"registro":"formale","finglish":"baayad esteraahat konid.","tts_fa":"باید استراحت کنید.","voce":"femminile","italiano":"deve riposare. (Lei)"}},
 {"finglish":"aab-e ziyaad bokhor.","italiano":"bevi molta acqua.","nota_it":"Bokhor è l'imperativo di khordan, che copre mangiare e bere: con aab, acqua, diventa bevi, e ziyaad, molto, sta dopo il nome con l'ezafe aab-e ziyaad, molta acqua.","tts_fa":"آب زیاد بخور.","voce":"femminile","registro":"informale","nota_registro":"Bokhor dà del tu; benushid, beva, è l'imperativo elegante di bere, quello con il Lei in una raccomandazione medica.","variante":{"registro":"formale","finglish":"aab-e ziyaad benushid.","tts_fa":"آب زیاد بنوشید.","voce":"femminile","italiano":"beva molta acqua. (Lei)"}},
 {"finglish":"daaro ro sar-e vaqt bokhor.","italiano":"prendi la medicina in orario.","nota_it":"Daaro ro marca la medicina come oggetto preciso, quella prescritta, e sar-e vaqt, letteralmente in testa al tempo, vuol dire puntuale, all'ora giusta: bokhor qui è prendi, perché in persiano la medicina si mangia.","tts_fa":"دارو رو سر وقت بخور.","voce":"maschile","registro":"informale","nota_registro":"Ro e bokhor sono parlate da tu; raa e bokhorid portano la stessa indicazione con il Lei, come su una prescrizione detta a voce.","variante":{"registro":"formale","finglish":"daaro raa sar-e vaqt bokhorid.","tts_fa":"دارو را سر وقت بخورید.","voce":"maschile","italiano":"prenda la medicina in orario. (Lei)"}},
 {"finglish":"age tab daari, be man zang bezan.","italiano":"se hai la febbre, chiamami.","nota_it":"Age apre la condizione parlata e daari, hai, resta all'indicativo perché la febbre è un fatto possibile: zang bezan, fai uno squillo, è il modo quotidiano di dire chiamami al telefono.","tts_fa":"اگه تب داری، به من زنگ بزن.","voce":"femminile","registro":"informale","nota_registro":"Age, daari e bezan danno del tu; agar, daarid e bezanid dicono la stessa condizione con il Lei, a una persona più grande o che non conosci.","variante":{"registro":"formale","finglish":"agar tab daarid, be man zang bezanid.","tts_fa":"اگر تب دارید، به من زنگ بزنید.","voce":"femminile","italiano":"se ha la febbre, mi chiami. (Lei)"}},
 {"finglish":"fardaa dobaare behet zang mizanam.","italiano":"domani ti richiamo.","nota_it":"Dobaare, di nuovo, trasforma la chiamata in un richiamo e behet attacca a te in una parola parlata: zang mizanam, faccio uno squillo, chiude con il verbo al presente che vale anche come futuro vicino.","tts_fa":"فردا دوباره بهت زنگ می‌زنم.","voce":"maschile","registro":"informale","nota_registro":"Behet è il a te parlato da tu; be shomaa dice a Lei per intero, come chiudendo una telefonata cortese.","variante":{"registro":"formale","finglish":"fardaa dobaare be shomaa zang mizanam.","tts_fa":"فردا دوباره به شما زنگ می‌زنم.","voce":"maschile","italiano":"domani la richiamo. (Lei)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-08","dayNumber":25,"topic":"Guarire e riposare: behtaram, esteraahat kon",
 "content":{
  "titolo_it":"Elham si prende cura di Francesco",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"salaam Francesco, emruz chetori? behtari?","italiano":"Ciao Francesco, oggi come stai? Stai meglio?","tts_fa":"سلام فرانچسکو، امروز چطوری؟ بهتری؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"salaam Elham, emruz behtaram, merci. vali hanuz khaste-am.","italiano":"Ciao Elham, oggi sto meglio, grazie. Ma sono ancora stanco.","tts_fa":"سلام الهام، امروز بهترم، مرسی. ولی هنوز خسته‌ام.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"baayad esteraahat koni va aab-e ziyaad bokhori.","italiano":"Devi riposare e bere molta acqua.","tts_fa":"باید استراحت کنی و آب زیاد بخوری.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"chashm, daaro ro ham sar-e vaqt mikhoram.","italiano":"Certo, prendo anche la medicina in orario.","tts_fa":"چشم، دارو رو هم سر وقت می‌خورم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"age tab daari, be man zang bezan.","italiano":"Se hai la febbre, chiamami.","tts_fa":"اگه تب داری، به من زنگ بزن.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"baashe, merci. fardaa dobaare behet zang mizanam.","italiano":"Va bene, grazie. Domani ti richiamo.","tts_fa":"باشه، مرسی. فردا دوباره بهت زنگ می‌زنم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aafiyat baashe! zud khub sho.","italiano":"Guarisci presto! Rimettiti in fretta.","tts_fa":"عافیت باشه! زود خوب شو.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"merci Elham, to kheili mehrabuni.","italiano":"Grazie Elham, sei molto gentile.","tts_fa":"مرسی الهام، تو خیلی مهربونی.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham fa la dottoressa e non la conosci: dille con il Lei che oggi stai meglio.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"salaam, emruz chetor hastid?","italiano":"Buongiorno, oggi come sta?","tts_fa":"سلام، امروز چطور هستید؟"},
    "opzioni":[
     {"finglish":"salaam, emruz behtar hastam, moteshakkeram.","italiano":"Buongiorno, oggi sto meglio, grazie. (formale)","nota_it":"Behtar hastam dice sto meglio per intero e moteshakkeram è il grazie con il Lei: tutta la risposta resta allo stesso livello cortese della domanda di Elham.","tts_fa":"سلام، امروز بهتر هستم، متشکرم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"khosh-haalam. esteraahat konid.","italiano":"Sono contenta. Riposi.","tts_fa":"خوشحالم. استراحت کنید."}},
     {"finglish":"salaam, emruz behtaram.","italiano":"Buongiorno, oggi sto meglio.","nota_it":"Behtaram, sto meglio, parla di te e non dà del tu a nessuno: funziona, e con moteshakkeram la risposta diventa pienamente cortese.","tts_fa":"سلام، امروز بهترم.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"bale, behtar hastid.","italiano":"Sì, sta meglio.","tts_fa":"بله، بهتر هستید."}},
     {"finglish":"salaam, emruz behtari, merci.","italiano":"Ciao, oggi stai meglio, grazie.","nota_it":"Behtari, stai meglio, rovescia la persona: sembra che sia Elham a essere stata malata, e merci resta il grazie parlato tra amici.","tts_fa":"سلام، امروز بهتری، مرسی.","reazione":{"nome":"Elham","genere":"femminile","finglish":"man? shomaa mariz budid!","italiano":"Io? Lei era malato!","tts_fa":"من؟ شما مریض بودید!"}},
    ]},
   {"situazione_it":"Francesco è ancora stanco: digli di riposare e bere molta acqua.",
    "battuta":{"nome":"Francesco","genere":"maschile","finglish":"hanuz khaste-am, che kaar konam?","italiano":"Sono ancora stanco, che cosa faccio?","tts_fa":"هنوز خسته‌ام، چه کار کنم؟"},
    "opzioni":[
     {"finglish":"esteraahat kon va aab-e ziyaad bokhor.","italiano":"Riposa e bevi molta acqua.","nota_it":"Esteraahat kon, fai riposo, e bokhor, bevi, sono i due imperativi da tu che servono a un amico stanco: riposo e acqua, nell'ordine in cui li deve fare.","tts_fa":"استراحت کن و آب زیاد بخور.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"chashm, esteraahat mikonam.","italiano":"Certo, riposo.","tts_fa":"چشم، استراحت می‌کنم."}},
     {"finglish":"bekhaab, fardaa behtar mishi.","italiano":"Dormi, domani starai meglio.","nota_it":"Bekhaab, dormi, è già una forma di riposo e behtar mishi, diventi meglio, rassicura Francesco: naturale, e con aab-e ziyaad bokhor il consiglio diventa completo.","tts_fa":"بخواب، فردا بهتر می‌شی.","accettabile":True,"reazione":{"nome":"Francesco","genere":"maschile","finglish":"khube, mikhaabam.","italiano":"Va bene, dormo.","tts_fa":"خوبه، می‌خوابم."}},
     {"finglish":"daaro ro nakhor va kaar kon.","italiano":"Non prendere la medicina e lavora.","nota_it":"Nakhor, non prendere, e kaar kon, lavora, vanno contro tutto il consiglio di guarigione: Francesco deve riposare e prendere la medicina in orario, non saltarla.","tts_fa":"دارو رو نخور و کار کن.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"e'? baayad esteraahat konam!","italiano":"Eh? Devo riposare!","tts_fa":"اه؟ باید استراحت کنم!"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Guarire con calma: emruz behtaram per dire che stai meglio, baayad esteraahat koni per il riposo dovuto, aab-e ziyaad bokhor per l'acqua, daaro ro sar-e vaqt bokhor per la medicina puntuale, age tab daari zang bezan per la condizione, dobaare behet zang mizanam per richiamare. Con il Lei: behtar hastam, moteshakkeram, konid, benushid, raa e bokhorid, agar e daarid, be shomaa."},
  "cultura":{"titolo_it":"Aafiyat baashe: che tu stia bene",
   "testo_it":"Quando qualcuno sta male, in una casa persiana la cura è anche compagnia: si porta un aash caldo, la zuppa densa di erbe e legumi, si versa chaai, si telefona il giorno dopo per chiedere behtari, stai meglio. L'augurio aafiyat baashe, che ci sia salute, si dice a chi guarisce e anche dopo uno starnuto: la salute, aafiyat, è un bene da augurare ad alta voce, non solo da sperare in silenzio. Elham che richiama Francesco domani fa esattamente questo.",
   "espressione":{"finglish":"aafiyat baashe","italiano":"guarisci presto / salute!","nota_it":"Aafiyat è la salute e il benessere, baashe è sia, che ci sia: l'augurio mette la salute davanti alla persona come un dono, ed è per questo che suona più caldo di un semplice guarisci.","tts_fa":"عافیت باشه"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"baayad esteraahat koni","opzioni":["baayad","esteraahat","koni"],"spiegazione_it":frasi[1]['nota_it'],"tts_fa":frasi[1]['tts_fa'],"voce":frasi[1]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «prendi la medicina in orario.»","risposta":frasi[3]['finglish'],"opzioni":[],"spiegazione_it":frasi[3]['nota_it'],"tts_fa":frasi[3]['tts_fa'],"voce":frasi[3]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[4]['finglish'],"opzioni":[],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
    {"tipo":"speak","consegna_it":"Dillo ad alta voce","risposta":frasi[5]['finglish'],"opzioni":[],"spiegazione_it":frasi[5]['nota_it'],"tts_fa":frasi[5]['tts_fa'],"voce":frasi[5]['voce']},
   ],
  },
 },
}
d['lessons'].append(lesson)
for f in frasi:
    card = copy.deepcopy(f)
    card.update({"topic":lesson['topic'],"box":0,"dueDate":lesson['date'],"due":False,
                 "seen":0,"correct":0,"wrong":0,"reps":0,"saved":False,"lastSeenDate":""})
    d['phrases'].append(card)
# gloss v3.11: ogni parola nuova della lezione (copertura ~100%)
d.setdefault('gloss', {}).update({
 'behtaram':'sto meglio','behtari':'stai meglio','moteshakkeram':'grazie (formale)',
 'koni':'che tu faccia / riposi','konid':'faccia / riposi (Lei)',
 'aab-e':'acqua di / molta acqua','ziyaad':'molto / molta',
 'benushid':'beva (Lei)','daaro':'medicina','vaqt':'tempo / orario',
 'behet':'a te','mizanam':'faccio / chiamo','chetori':'come stai',
 'chetor':'come','hastid':'siete / sta (Lei)','hanuz':'ancora',
 'khaste-am':'sono stanco/a','bokhori':'che tu beva / prenda',
 'mikhoram':'prendo / mangio','baashe':'va bene / sia','aafiyat':'salute / benessere',
 'mehrabuni':'sei gentile','khosh-haalam':'sono contento/a',
 'budid':'eravate / era (Lei)','kaar':'lavoro / cosa da fare',
 'mishi':'diventi / starai','mikhaabam':'dormo','nakhor':'non prendere / non mangiare',
 'mikonam':'faccio / riposo','kon':'fa / riposa','kheili':'molto','mariz':'malato/a',
})
d['seedVersion'] = 23
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
