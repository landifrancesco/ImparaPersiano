#!/usr/bin/env python3
"""Giorno 22 (2027-01-05): dal dottore, saram dard mikone, aggiunta nella
run di giovedi' 2026-12-24 in coda al percorso, senza spostare
date/dayNumber esistenti (progressi intoccabili). Apre l'Unita' 4
(giorni 22-28, Salute e appuntamenti)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 19 and max(l['dayNumber'] for l in d['lessons']) == 21
frasi = [
 {"finglish":"saram dard mikone","italiano":"mi fa male la testa","nota_it":"Saram è la mia testa, con la -am attaccata a sar, e dard mikone dice che fa dolore: il persiano mette la parte del corpo davanti, così chi ascolta capisce subito dove sta il problema.","tts_fa":"سرم درد می‌کنه","voce":"maschile","registro":"informale","nota_registro":"Mikone è la forma parlata; mikonad, con la desinenza intera, è la stessa frase detta in modo curato, per esempio al dottore.","variante":{"registro":"formale","finglish":"saram dard mikonad","tts_fa":"سرم درد می‌کند","voce":"maschile","italiano":"mi fa male la testa (formale)"}},
 {"finglish":"golaam dard mikone va tab daaram","italiano":"mi fa male la gola e ho la febbre","nota_it":"Golaam porta la -am di mio su golaa, la gola, e tab daaram usa daashtan, avere, perché la febbre in persiano si ha, non si è: due sintomi in una frase sola, come li elenca chi sta male.","tts_fa":"گلوم درد می‌کنه و تب دارم","voce":"femminile","registro":"informale","nota_registro":"Golaam e mikone sono parlate; golaayam e mikonad dicono gli stessi sintomi per intero, adatti a una visita con il Lei.","variante":{"registro":"formale","finglish":"golaayam dard mikonad va tab daaram","tts_fa":"گلویم درد می‌کند و تب دارم","voce":"femminile","italiano":"mi fa male la gola e ho la febbre (formale)"}},
 {"finglish":"baayad doktor beram","italiano":"devo andare dal dottore","nota_it":"Baayad, bisogna, regge il congiuntivo beram, che io vada: nel parlato doktor beram basta a dire dal dottore, perché la destinazione si capisce dalla persona, non serve una preposizione.","tts_fa":"باید دکتر برم","voce":"maschile","registro":"informale","nota_registro":"Beram è il congiuntivo parlato; pish-e doktor beravam aggiunge pish-e, presso, e la forma intera beravam per il registro curato.","variante":{"registro":"formale","finglish":"baayad pish-e doktor beravam","tts_fa":"باید پیش دکتر بروم","voce":"maschile","italiano":"devo andare dal dottore (formale)"}},
 {"finglish":"emruz baraam nobat migiri?","italiano":"mi prenoti un appuntamento per oggi?","nota_it":"Nobat è il turno, l'appuntamento: migiri, prendi, viene da gereftan, e prendere un turno è proprio come il persiano dice prenotare una visita, con baraam, per me, in una parola sola.","tts_fa":"امروز برام نوبت می‌گیری؟","voce":"femminile","registro":"informale","nota_registro":"Baraam e migiri danno del tu; baraaye man e migirid, con la desinenza -id, chiedono l'appuntamento con il Lei, per esempio alla segreteria dello studio.","variante":{"registro":"formale","finglish":"emruz baraaye man nobat migirid?","tts_fa":"امروز برای من نوبت می‌گیرید؟","voce":"femminile","italiano":"mi prenota un appuntamento per oggi? (Lei)"}},
 {"finglish":"daru ro ruzi do baar bokhor","italiano":"prendi la medicina due volte al giorno","nota_it":"Ruzi è al giorno, con la -i che trasforma ruz, giorno, in frequenza, e baar conta le volte: do baar, due volte. Bokhor, da khordan, vale sia mangia sia prendi, perché la medicina in persiano si mangia.","tts_fa":"دارو رو روزی دو بار بخور","voce":"femminile","registro":"informale","nota_registro":"Ro e bokhor danno del tu; raa e bokhorid portano la prescrizione al Lei, come la direbbe il dottore a un paziente adulto.","variante":{"registro":"formale","finglish":"daru raa ruzi do baar bokhorid","tts_fa":"دارو را روزی دو بار بخورید","voce":"femminile","italiano":"prenda la medicina due volte al giorno (Lei)"}},
 {"finglish":"esteraahat kon, zud khub mishi","italiano":"riposati, guarirai presto","nota_it":"Esteraahat kon unisce il nome riposo con kardan, fare, come tanti verbi persiani, e khub mishi, diventi bene, guarda avanti: guarire si dice diventare bene, con zud, presto, a dare speranza.","tts_fa":"استراحت کن، زود خوب می‌شی","voce":"maschile","registro":"informale","nota_registro":"Kon e mishi danno del tu; konid e mishavid augurano la guarigione con il Lei, per esempio a una persona anziana.","variante":{"registro":"formale","finglish":"esteraahat konid, zud khub mishavid","tts_fa":"استراحت کنید، زود خوب می‌شوید","voce":"maschile","italiano":"si riposi, guarirà presto (Lei)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-05","dayNumber":22,"topic":"Dal dottore: saram dard mikone",
 "unitTitle":"Salute e appuntamenti",
 "content":{
  "titolo_it":"Francesco sta male: dal dottore con Elham",
  "dialogo":[
   {"nome":"Francesco","genere":"maschile","finglish":"Elham, saram dard mikone va golaam ham dard mikone.","italiano":"Elham, mi fa male la testa e mi fa male anche la gola.","tts_fa":"الهام، سرم درد می‌کنه و گلوم هم درد می‌کنه.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"tab ham daari?","italiano":"Hai anche la febbre?","tts_fa":"تب هم داری؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"aare, yekam tab daaram. baayad doktor beram.","italiano":"Sì, ho un po' di febbre. Devo andare dal dottore.","tts_fa":"آره، یکم تب دارم. باید دکتر برم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"emruz baraat nobat migiram.","italiano":"Ti prenoto un appuntamento per oggi.","tts_fa":"امروز برات نوبت می‌گیرم.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"merci. daru ham baayad bokhoram?","italiano":"Grazie. Devo anche prendere una medicina?","tts_fa":"مرسی. دارو هم باید بخورم؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aare, daru ro ruzi do baar bokhor va esteraahat kon.","italiano":"Sì, prendi la medicina due volte al giorno e riposati.","tts_fa":"آره، دارو رو روزی دو بار بخور و استراحت کن.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"chashm, esteraahat mikonam.","italiano":"Certo, mi riposo.","tts_fa":"چشم، استراحت می‌کنم.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Francesco ha mal di gola e febbre: digli con affetto di riposare, che guarirà presto.",
    "battuta":{"nome":"Francesco","genere":"maschile","finglish":"golaam dard mikone va tab daaram.","italiano":"Mi fa male la gola e ho la febbre.","tts_fa":"گلوم درد می‌کنه و تب دارم."},
    "opzioni":[
     {"finglish":"esteraahat kon, zud khub mishi.","italiano":"Riposati, guarirai presto.","nota_it":"Khub mishi guarda avanti, diventi bene, e zud promette presto: è l'augurio completo, perché unisce il consiglio di riposare alla speranza di guarire.","tts_fa":"استراحت کن، زود خوب می‌شی.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"merci, Elham!","italiano":"Grazie, Elham!","tts_fa":"مرسی، الهام!"}},
     {"finglish":"esteraahat kon va aab bokhor.","italiano":"Riposati e bevi acqua.","nota_it":"Il consiglio è naturale e gentile, con aab bokhor a dare qualcosa di concreto da fare: aggiungendo zud khub mishi l'augurio di guarigione diventa esplicito.","tts_fa":"استراحت کن و آب بخور.","accettabile":True,"reazione":{"nome":"Francesco","genere":"maschile","finglish":"khube, merci!","italiano":"Va bene, grazie!","tts_fa":"خوبه، مرسی!"}},
     {"finglish":"zud boro sar-e kaar!","italiano":"Vai subito al lavoro!","nota_it":"Boro, vai, con sar-e kaar, al lavoro, manda chi ha la febbre a lavorare: il significato va contro la situazione, che chiedeva riposo e affetto.","tts_fa":"زود برو سر کار!","reazione":{"nome":"Francesco","genere":"maschile","finglish":"e'? tab daaram!","italiano":"Eh? Ho la febbre!","tts_fa":"اه؟ تب دارم!"}},
    ]},
   {"situazione_it":"Elham fa la segretaria dello studio medico: chiedile con il Lei un appuntamento per oggi.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"salaam, befarmayid?","italiano":"Buongiorno, mi dica?","tts_fa":"سلام، بفرمایید؟"},
    "opzioni":[
     {"finglish":"salaam, emruz baraaye man nobat migirid?","italiano":"Buongiorno, mi prenota un appuntamento per oggi? (Lei)","nota_it":"Baraaye man e migirid portano il Lei in ogni pezzo della frase: nobat, il turno, è la parola giusta per l'appuntamento dal dottore.","tts_fa":"سلام، امروز برای من نوبت می‌گیرید؟","reazione":{"nome":"Elham","genere":"femminile","finglish":"chashm, emruz nobat hast.","italiano":"Certo, oggi c'è un appuntamento.","tts_fa":"چشم، امروز نوبت هست."}},
     {"finglish":"salaam, emruz nobat hast?","italiano":"Buongiorno, oggi c'è un appuntamento?","nota_it":"Hast, c'è, chiede se un turno esiste senza dare né del tu né del Lei: funziona, e con migirid la richiesta diventa più completa e cortese.","tts_fa":"سلام، امروز نوبت هست؟","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"aare, nobat hast.","italiano":"Sì, c'è un appuntamento.","tts_fa":"آره، نوبت هست."}},
     {"finglish":"salaam, emruz baraam nobat migiri?","italiano":"Ciao, mi prenoti un appuntamento per oggi?","nota_it":"Il significato è quello giusto, ma baraam e migiri danno del tu: tra amici è perfetto, con la segreteria dello studio servono baraaye man e la desinenza -id.","tts_fa":"سلام، امروز برام نوبت می‌گیری؟","reazione":{"nome":"Elham","genere":"femminile","finglish":"baa man migirid begu!","italiano":"Con me di' migirid!","tts_fa":"با من می‌گیرید بگو!"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Dire dove fa male e cosa fare: parte del corpo più -am e dard mikone (saram, golaam), tab daaram per la febbre, baayad più il congiuntivo per il dovere (baayad doktor beram), nobat gereftan per prenotare. Con il Lei le desinenze si allungano: mikonad, beravam, migirid, bokhorid, mishavid."},
  "cultura":{"titolo_it":"Khoda bad nade: l'augurio a chi sta male",
   "testo_it":"Quando qualcuno sta male, in persiano si dice khoda bad nade, che Dio non dia il male, cioè che non sia niente di grave: è il primo augurio, prima ancora dei consigli. Poi arriva la cura di casa: una aash calda, la zuppa densa di erbe e legumi, e il chaai con il nabat, lo zucchero candito che si scioglie piano. Chi visita un malato porta frutta e resta poco, per non stancarlo: la premura si misura anche nel sapere quando andare via. Sentire khoda bad nade detto con calore fa già sentire un po' meglio.",
   "espressione":{"finglish":"khoda bad nade","italiano":"che non sia niente di grave (letteralmente: Dio non dia il male)","nota_it":"Nade è che non dia, il congiuntivo negativo di daadan: l'augurio chiede che il male resti lontano, ed è la frase che apre ogni visita a chi sta male.","tts_fa":"خدا بد نده"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"daru ro ruzi do baar bokhor","opzioni":["daru","ro","ruzi","do","baar","bokhor"],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «mi fa male la testa»","risposta":frasi[0]['finglish'],"opzioni":[],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[1]['finglish'],"opzioni":[],"spiegazione_it":frasi[1]['nota_it'],"tts_fa":frasi[1]['tts_fa'],"voce":frasi[1]['voce']},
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
 'saram':'la mia testa','sar':'testa','golaam':'la mia gola',
 'golaayam':'la mia gola (formale)','golaa':'gola','tab':'febbre',
 'doktor':'dottore','pish-e':'presso / da','nobat':'appuntamento / turno',
 'migiri':'prendi / prenoti','migirid':'prendete / prenota (Lei)',
 'migiram':'prendo / prenoto','daru':'medicina','ruzi':'al giorno',
 'baar':'volta','mishi':'diventi / guarisci','mishavid':'diventate / guarirà (Lei)',
 'yekam':'un po’','khoda':'Dio','bad':'male / cattivo',
 'nade':'che non dia','aash':'zuppa densa persiana','sar-e':'a / verso',
})
d['seedVersion'] = 20
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
