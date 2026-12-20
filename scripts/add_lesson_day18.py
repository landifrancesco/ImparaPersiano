#!/usr/bin/env python3
import json, copy
p='data/seed.json'
d=json.load(open(p))
assert d['seedVersion']==14 and max(l['dayNumber'] for l in d['lessons'])==17
frasi=[
 {"finglish":"be nazaram in film qashange, chon daastaanesh khube","italiano":"secondo me questo film è bello, perché la sua storia è bella","nota_it":"Chon introduce il motivo: prima l'opinione con be nazaram, poi la ragione. Daastaanesh = la sua storia, con -esh attaccato a daastaan.","tts_fa":"به نظرم این فیلم قشنگه، چون داستانش خوبه","voce":"maschile","registro":"informale","nota_registro":"Be nazar-e man per intero, zibaast e khub ast con ast detto tutto: registro curato, da ufficio o con persone più grandi.","variante":{"registro":"formale","finglish":"be nazar-e man in film zibaast, chon daastaanash khub ast","tts_fa":"به نظر من این فیلم زیباست، چون داستانش خوب است","voce":"maschile"}},
 {"finglish":"man chaai dust daaram, chon aaraamam mikone","italiano":"mi piace il tè perché mi rilassa","nota_it":"Dust daaram con una cosa significa mi piace (letteralmente: ho amicizia per…). Aaraamam mikone = mi rende tranquillo, mi rilassa.","tts_fa":"من چایی دوست دارم، چون آرامم می‌کنه","voce":"femminile","registro":"informale","nota_registro":"Raa segna l'oggetto per intero (nel parlato qui cade) e mikonad è fa detto tutto, invece del parlato mikone.","variante":{"registro":"formale","finglish":"man chaai raa dust daaram, chon aaraamam mikonad","tts_fa":"من چایی را دوست دارم، چون آرامم می‌کند","voce":"femminile"}},
 {"finglish":"emruz khune mimunam, chon havaa abri-e","italiano":"oggi resto a casa perché il tempo è nuvoloso","nota_it":"Mimunam = resto. Havaaa abri-e: il tempo è nuvoloso, con la -e finale parlata che vale è.","tts_fa":"امروز خونه می‌مونم، چون هوا ابریه","voce":"maschile","registro":"informale","nota_registro":"Dar khaane e mimaanam sono le forme per intero; khune e mimunam sono quelle di ogni giorno tra amici.","variante":{"registro":"formale","finglish":"emruz dar khaane mimaanam, chon havaa abri ast","tts_fa":"امروز در خانه می‌مانم، چون هوا ابری است","voce":"maschile"}},
 {"finglish":"to cheraa naraahati","italiano":"tu perché sei triste?","nota_it":"Cheraa chiede il motivo e chon lo spiega: cheraa naraahati? e la risposta comincia con chon… Naraahat = triste o preoccupato, la -i finale vale sei.","tts_fa":"تو چرا ناراحتی؟","voce":"femminile","registro":"informale","nota_registro":"Con shomaa e hastid dai del Lei: per un professore, una persona anziana o uno sconosciuto.","variante":{"registro":"formale","finglish":"shomaa cheraa naraahat hastid","tts_fa":"شما چرا ناراحت هستید؟","voce":"femminile","italiano":"Lei perché è triste?"}},
 {"finglish":"pas baa ham chaai bokhorim","italiano":"allora beviamo il tè insieme","nota_it":"Pas tira la conclusione: dopo un motivo o una notizia, pas più la proposta. Baa ham = insieme, bokhorim = beviamo o mangiamo.","tts_fa":"پس با هم چایی بخوریم","voce":"femminile","registro":"informale","nota_registro":"Benushim è beviamo per intero e cortese, da tavola formale; bokhorim è il beviamo di tutti i giorni.","variante":{"registro":"formale","finglish":"pas baa ham chaai benushim","tts_fa":"پس با هم چایی بنوشیم","voce":"femminile"}},
 {"finglish":"age khaste-i, esteraahat kon","italiano":"se sei stanco, riposati","nota_it":"Age apre la condizione (se…), poi arriva il consiglio con l'imperativo kon. Esteraahat è il riposo: esteraahat kon vale riposati.","tts_fa":"اگه خسته‌ای، استراحت کن","voce":"maschile","registro":"informale","nota_registro":"Agar e konid sono le forme del Lei; age e kon sono il tu tra amici.","variante":{"registro":"formale","finglish":"agar khaste hastid, esteraahat konid","tts_fa":"اگر خسته هستید، استراحت کنید","voce":"maschile","italiano":"se è stanco, si riposi (Lei)"}},
]
# fix typo guard: havaa spelled with double a in nota is fine, but keep clean
frasi[2]['nota_it']=frasi[2]['nota_it'].replace('Havaaa','Havaa')
def q(f,others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson={
 "date":"2027-01-01","dayNumber":18,"topic":"Perché e quindi: chon, pas",
 "content":{
  "titolo_it":"Dare motivi: cheraa, chon, pas",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"emshab film bebinim?","italiano":"Stasera guardiamo un film?","tts_fa":"امشب فیلم ببینیم؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"aare, be nazaram in film qashange.","italiano":"Sì, secondo me questo film è bello.","tts_fa":"آره، به نظرم این فیلم قشنگه.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"cheraa?","italiano":"Perché?","tts_fa":"چرا؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"chon daastaanesh khube va aaraamam mikone.","italiano":"Perché la sua storia è bella e mi rilassa.","tts_fa":"چون داستانش خوبه و آرامم می‌کنه.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"pas chaai ham bokhorim!","italiano":"Allora beviamo anche il tè!","tts_fa":"پس چایی هم بخوریم!","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"aare, vali aval esteraahat mikonam, khaste-am.","italiano":"Sì, ma prima mi riposo, sono stanco.","tts_fa":"آره، ولی اول استراحت می‌کنم، خسته‌ام.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"baashe, pas ba'dan film bebinim.","italiano":"Va bene, allora dopo guardiamo il film.","tts_fa":"باشه، پس بعداً فیلم ببینیم.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham chiede perché ti piace il film: dai il motivo con chon.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"cheraa in film ro dust daari?","italiano":"Perché ti piace questo film?","tts_fa":"چرا این فیلم رو دوست داری؟"},
    "opzioni":[
     {"finglish":"chon daastaanesh khube.","italiano":"Perché la sua storia è bella.","nota_it":"Chon risponde a cheraa con il motivo vero: la storia del film. È la coppia da ricordare, domanda e risposta.","tts_fa":"چون داستانش خوبه.","reazione":{"nome":"Elham","genere":"femminile","finglish":"pas emshab bebinim!","italiano":"Allora stasera guardiamolo!","tts_fa":"پس امشب ببینیم!"}},
     {"finglish":"daastaanesh khube.","italiano":"La sua storia è bella.","nota_it":"Naturale e chiaro anche senza chon: il motivo si capisce lo stesso. Con chon davanti la risposta a cheraa è completa.","tts_fa":"داستانش خوبه.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"aare, daastaanesh kheyli khube!","italiano":"Sì, la sua storia è molto bella!","tts_fa":"آره، داستانش خیلی خوبه!"}},
     {"finglish":"chon havaa abri-e.","italiano":"Perché il tempo è nuvoloso.","nota_it":"La forma con chon è giusta, ma il motivo è un altro: il tempo nuvoloso spiega perché resti a casa, non perché il film ti piace.","tts_fa":"چون هوا ابریه.","reazione":{"nome":"Elham","genere":"femminile","finglish":"e'? havaa abri-e?","italiano":"Eh? È nuvoloso?","tts_fa":"اه؟ هوا ابریه؟"}},
    ]},
   {"situazione_it":"Il professore è stanco: consiglia il riposo con il Lei.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"ostaad emruz kheyli khaste ast.","italiano":"Il professore oggi è molto stanco.","tts_fa":"استاد امروز خیلی خسته است."},
    "opzioni":[
     {"finglish":"agar khaste hastid, esteraahat konid.","italiano":"Se è stanco, si riposi (Lei).","nota_it":"Agar apre la condizione e konid dà del Lei: il consiglio cortese giusto per un professore.","tts_fa":"اگر خسته هستید، استراحت کنید.","reazione":{"nome":"Elham","genere":"femminile","finglish":"aali-e, merci!","italiano":"Perfetto, grazie!","tts_fa":"عالیه، مرسی!"}},
     {"finglish":"pas esteraahat konid.","italiano":"Allora si riposi (Lei).","nota_it":"Cortese e naturale, con konid del Lei: manca solo la condizione con agar, ma il consiglio arriva lo stesso.","tts_fa":"پس استراحت کنید.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"pas zud esteraahat konid.","italiano":"Allora si riposi presto.","tts_fa":"پس زود استراحت کنید."}},
     {"finglish":"age khaste-i, esteraahat kon.","italiano":"Se sei stanco, riposati (tu).","nota_it":"Il significato è giusto, ma age e kon danno del tu: con il professore serve il Lei, agar… konid.","tts_fa":"اگه خسته‌ای، استراحت کن.","reazione":{"nome":"Elham","genere":"femminile","finglish":"baa ostaad konid begu!","italiano":"Con il professore di' konid!","tts_fa":"با استاد کنید بگو!"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Motivo e conclusione: cheraa? (perché?) → chon… (perché…) per spiegare, pas… (allora, quindi…) per concludere o proporre. E la condizione: age… (se…) più un consiglio, per esempio esteraahat kon (riposati)."},
  "cultura":{"titolo_it":"Cheraa e chon: la conversazione davanti al chaai",
   "testo_it":"In Persia una conversazione vera, davanti a un bicchiere di chaai, va avanti a motivi: un film è bello, cheraa? La risposta comincia con chon e racconta una storia, un ricordo, un verso di Hafez. Poi qualcuno tira la conclusione con pas: pas chaai bokhorim, allora beviamo il tè. Saper dire perché, e non solo cosa, è il passo che trasforma frasi imparate in una chiacchierata vera con Elham e gli amici.",
   "espressione":{"finglish":"chon daastaanesh khube","italiano":"perché la sua storia è bella","nota_it":"Chon più il motivo: la risposta più semplice a cheraa, per un film, un libro o una giornata intera.","tts_fa":"چون داستانش خوبه"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"pas baa ham chaai bokhorim","opzioni":["pas","baa","ham","chaai","bokhorim"],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «se sei stanco, riposati»","risposta":frasi[5]['finglish'],"opzioni":[],"spiegazione_it":frasi[5]['nota_it'],"tts_fa":frasi[5]['tts_fa'],"voce":frasi[5]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[2]['finglish'],"opzioni":[],"spiegazione_it":frasi[2]['nota_it'],"tts_fa":frasi[2]['tts_fa'],"voce":frasi[2]['voce']},
    {"tipo":"speak","consegna_it":"Dillo ad alta voce","risposta":frasi[3]['finglish'],"opzioni":[],"spiegazione_it":frasi[3]['nota_it'],"tts_fa":frasi[3]['tts_fa'],"voce":frasi[3]['voce']},
   ],
  },
 },
}
d['lessons'].append(lesson)
for f in frasi:
    card=copy.deepcopy(f); card.update({"topic":lesson['topic'],"box":0,"dueDate":lesson['date'],"due":False,"seen":0,"correct":0,"wrong":0,"reps":0,"saved":False,"lastSeenDate":""})
    d['phrases'].append(card)
d['seedVersion']=15
json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)
print('ok lessons',len(d['lessons']),'phrases',len(d['phrases']),'seedVersion',d['seedVersion'])
