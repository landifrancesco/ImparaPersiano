#!/usr/bin/env python3
"""Giorno 19 (2027-01-02): lezione speciale Shab-e Yalda, aggiunta nella
run di lunedi' 2026-12-21 (notte piu' lunga dell'anno) in coda al percorso,
senza spostare date/dayNumber esistenti (progressi intoccabili)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 16 and max(l['dayNumber'] for l in d['lessons']) == 18
frasi = [
 {"finglish":"shab-e yaldaa deraaztarin shab-e saale","italiano":"la notte di Yalda è la notte più lunga dell'anno","nota_it":"Deraaztarin è il superlativo: deraaz (lungo) più -tarin fa il più lungo. Shab-e saal lega le due parole con l'ezafe -e: la notte dell'anno, quella del solstizio d'inverno.","tts_fa":"شب یلدا درازترین شب ساله","voce":"femminile","registro":"informale","nota_registro":"La -e finale parlata vale è; nella forma curata si dice ast per intero.","variante":{"registro":"formale","finglish":"shab-e yaldaa deraaztarin shab-e saal ast","tts_fa":"شب یلدا درازترین شب سال است","voce":"femminile"}},
 {"finglish":"anaar va hendevune ro ru-ye sofreh gozaashtam","italiano":"ho messo il melograno e l'anguria sulla sofreh","nota_it":"Gozaashtam è ho messo, passato di gozaashtan, e ru-ye vuol dire sopra. Anaar e hendevune, rossi come il sole che torna, sono i frutti simbolo della tavola di Yalda.","tts_fa":"انار و هندونه رو روی سفره گذاشتم","voce":"maschile","registro":"informale","nota_registro":"Ro è l'oggetto nel parlato e hendevune è l'anguria di ogni giorno; raa e hendevaane sono le forme per intero.","variante":{"registro":"formale","finglish":"anaar va hendevaane raa ru-ye sofreh gozaashtam","tts_fa":"انار و هندوانه را روی سفره گذاشتم","voce":"maschile"}},
 {"finglish":"aajil bokhor, baraaye zemestaan khube","italiano":"mangia l'ajil, fa bene per l'inverno","nota_it":"Aajil è il misto di frutta secca e noci della sofreh: si sgranocchia tutta la sera e, secondo la tradizione, dà energia per affrontare il freddo dell'inverno, zemestaan.","tts_fa":"آجیل بخور، برای زمستان خوبه","voce":"femminile","registro":"informale","nota_registro":"Bokhor è l'imperativo del tu, da amici alla stessa tavola; con il Lei diventa bokhorid e khube si dice khub ast.","variante":{"registro":"formale","finglish":"aajil bokhorid, baraaye zemestaan khub ast","tts_fa":"آجیل بخورید، برای زمستان خوب است","voce":"femminile","italiano":"mangi l'ajil (Lei), fa bene per l'inverno"}},
 {"finglish":"man divaan-e Haafez ro baaz mikonam","italiano":"apro il Divan di Hafez","nota_it":"Baaz mikonam vuol dire apro: a Yalda si apre a caso il Divan di Hafez, il libro delle sue poesie, e il verso che esce si legge come un augurio per l'anno che viene, il faal-e Haafez.","tts_fa":"من دیوان حافظ رو باز می‌کنم","voce":"maschile","registro":"informale","nota_registro":"Ro segna l'oggetto nel parlato; nella forma curata lo stesso oggetto prende raa.","variante":{"registro":"formale","finglish":"man divaan-e Haafez raa baaz mikonam","tts_fa":"من دیوان حافظ را باز می‌کنم","voce":"maschile"}},
 {"finglish":"yaldaat mobarak, Francesco!","italiano":"buona Yalda, Francesco!","nota_it":"Yaldaat è la tua Yalda, con -at attaccato alla parola, e mobarak porta l'augurio: è la formula che ci si scambia appena ci si siede alla tavola, come un buon anno in miniatura.","tts_fa":"یلدات مبارک، فرانچسکو!","voce":"femminile","registro":"informale","nota_registro":"Il -at del tu è da amici e famiglia; con il Lei si dice yaldaa-ye shomaa e si chiude con baashad, sia.","variante":{"registro":"formale","finglish":"yaldaa-ye shomaa mobarak baashad","tts_fa":"یلدای شما مبارک باشد","voce":"femminile","italiano":"buona Yalda a Lei"}},
 {"finglish":"emshab dir mikhaabim va daastaan mikhunim","italiano":"stasera dormiamo tardi e leggiamo storie","nota_it":"Dir è tardi e mikhaabim è dormiamo: la veglia è il cuore di Yalda, si resta svegli insieme nella notte più lunga, tra daastaan, poesie e chaai, finché la luce comincia a tornare.","tts_fa":"امشب دیر می‌خوابیم و داستان می‌خونیم","voce":"maschile","registro":"informale","nota_registro":"Mikhunim è leggiamo nel parlato; mikhaanim è la stessa parola detta per intero, da lettura formale.","variante":{"registro":"formale","finglish":"emshab dir mikhaabim va daastaan mikhaanim","tts_fa":"امشب دیر می‌خوابیم و داستان می‌خوانیم","voce":"maschile"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-02","dayNumber":19,"topic":"Shab-e Yalda: la notte più lunga",
 "content":{
  "titolo_it":"Shab-e Yalda alla tavola di Elham",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"salaam Francesco, yaldaat mobarak!","italiano":"Ciao Francesco, buona Yalda!","tts_fa":"سلام فرانچسکو، یلدات مبارک!","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"merci Elham! shab-e yaldaa deraaztarin shab-e saale, doroste?","italiano":"Grazie Elham! La notte di Yalda è la notte più lunga dell'anno, giusto?","tts_fa":"مرسی الهام! شب یلدا درازترین شب ساله، درسته؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aare! anaar va hendevune ru-ye sofreh-st.","italiano":"Sì! Il melograno e l'anguria sono sulla sofreh.","tts_fa":"آره! انار و هندونه روی سفره‌ست.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"beh-beh! aajil ham hast?","italiano":"Che meraviglia! C'è anche l'ajil?","tts_fa":"به‌به! آجیل هم هست؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aare, aajil bokhor. ba'dan faal-e Haafez migirim.","italiano":"Sì, mangia l'ajil. Dopo facciamo il faal-e Hafez.","tts_fa":"آره، آجیل بخور. بعداً فال حافظ می‌گیریم.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"man divaan-e Haafez ro baaz mikonam.","italiano":"Apro io il Divan di Hafez.","tts_fa":"من دیوان حافظ رو باز می‌کنم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aali-e! emshab dir mikhaabim va daastaan mikhunim.","italiano":"Perfetto! Stasera dormiamo tardi e leggiamo storie.","tts_fa":"عالیه! امشب دیر می‌خوابیم و داستان می‌خونیم.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham ti offre l'ajil sulla sofreh di Yalda: accetta con gusto.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"aajil mikhaai?","italiano":"Vuoi l'ajil?","tts_fa":"آجیل می‌خوای؟"},
    "opzioni":[
     {"finglish":"aare, merci! aajil dust daaram.","italiano":"Sì, grazie! L'ajil mi piace.","nota_it":"Dust daaram con una cosa dice che ti piace: alla tavola di Yalda è la risposta calda che fa piacere a chi ospita, tra taarof e vero gusto.","tts_fa":"آره، مرسی! آجیل دوست دارم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"befarmayid, aajil bokhor!","italiano":"Prego, mangia l'ajil!","tts_fa":"بفرمایید، آجیل بخور!"}},
     {"finglish":"aare, merci!","italiano":"Sì, grazie!","nota_it":"Naturale e cortese, l'accettazione arriva chiara: aggiungendo aajil dust daaram dici anche che ti piace davvero, non solo che accetti.","tts_fa":"آره، مرسی!","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"noosh-e joon!","italiano":"Buon appetito!","tts_fa":"نوش جون!"}},
     {"finglish":"na, emshab zud mikhaabam.","italiano":"No, stasera dormo presto.","nota_it":"Zud è presto, il contrario della veglia: a Yalda si resta svegli a lungo insieme, quindi questa risposta chiude la serata invece di viverla.","tts_fa":"نه، امشب زود می‌خوابم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"e'? emshab shab-e yaldaa-st!","italiano":"Eh? Stasera è la notte di Yalda!","tts_fa":"اه؟ امشب شب یلداست!"}},
    ]},
   {"situazione_it":"Devi fare gli auguri di Yalda al professore, con il Lei.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"baraaye ostaad chi begim?","italiano":"Per il professore cosa diciamo?","tts_fa":"برای استاد چی بگیم؟"},
    "opzioni":[
     {"finglish":"yaldaa-ye shomaa mobarak baashad.","italiano":"Buona Yalda a Lei.","nota_it":"Shomaa dà del Lei e baashad, sia, chiude l'augurio in forma curata: è la formula giusta per un professore o una persona anziana.","tts_fa":"یلدای شما مبارک باشد.","reazione":{"nome":"Elham","genere":"femminile","finglish":"aali-e, merci!","italiano":"Perfetto, grazie!","tts_fa":"عالیه، مرسی!"}},
     {"finglish":"yaldaa mobarak baashad.","italiano":"Che la Yalda sia benedetta.","nota_it":"Baashad tiene già il registro formale, quindi l'augurio funziona: con yaldaa-ye shomaa davanti diventa personale, rivolto proprio a lui.","tts_fa":"یلدا مبارک باشد.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"khube, baashad rasmi-e!","italiano":"Va bene, baashad è formale!","tts_fa":"خوبه، باشد رسمیه!"}},
     {"finglish":"yaldaat mobarak!","italiano":"Buona Yalda (a te)!","nota_it":"Il significato è quello giusto, ma il -at di yaldaat dà del tu: tra amici è perfetto, con il professore serve il Lei, yaldaa-ye shomaa.","tts_fa":"یلدات مبارک!","reazione":{"nome":"Elham","genere":"femminile","finglish":"baa ostaad shomaa begu!","italiano":"Con il professore di' shomaa!","tts_fa":"با استاد شما بگو!"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Tre strumenti di Yalda: il superlativo con -tarin (deraaztarin, il più lungo), l'ezafe che lega le parole (shab-e yaldaa, faal-e Haafez, divaan-e Haafez) e l'augurio con mobarak (yaldaat mobarak tra amici, yaldaa-ye shomaa mobarak baashad con il Lei)."},
  "cultura":{"titolo_it":"Shab-e Yalda: la notte più lunga, la luce che torna",
   "testo_it":"Shab-e Yalda è la notte del solstizio d'inverno, la più lunga dell'anno, e in Persia si passa insieme, in famiglia o con gli amici, restando svegli a lungo. Sulla sofreh ci sono anaar e hendevune, rossi come il sole e l'alba che da domani tornano a crescere, e l'aajil da sgranocchiare tra una storia e l'altra. Poi si fa il faal-e Haafez: si apre a caso il Divan del poeta di Shiraz e il verso uscito si legge come un augurio. È una festa antichissima, della cultura persiana e della luce, molto prima di qualsiasi stato moderno.",
   "espressione":{"finglish":"yaldaat mobarak","italiano":"buona Yalda (a te)","nota_it":"L'augurio della notte più lunga: -at è il tuo degli amici, mobarak è l'augurio. Con il Lei diventa yaldaa-ye shomaa mobarak baashad.","tts_fa":"یلدات مبارک"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"anaar va hendevune ro ru-ye sofreh gozaashtam","opzioni":["anaar","va","hendevune","ro","ru-ye","sofreh","gozaashtam"],"spiegazione_it":frasi[1]['nota_it'],"tts_fa":frasi[1]['tts_fa'],"voce":frasi[1]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «stasera dormiamo tardi e leggiamo storie»","risposta":frasi[5]['finglish'],"opzioni":[],"spiegazione_it":frasi[5]['nota_it'],"tts_fa":frasi[5]['tts_fa'],"voce":frasi[5]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[0]['finglish'],"opzioni":[],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"speak","consegna_it":"Dillo ad alta voce","risposta":frasi[3]['finglish'],"opzioni":[],"spiegazione_it":frasi[3]['nota_it'],"tts_fa":frasi[3]['tts_fa'],"voce":frasi[3]['voce']},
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
 'deraaztarin':'il più lungo','saal':"anno",'saale':"è … dell'anno",
 'hendevune':'anguria','hendevaane':'anguria (formale)','ru-ye':'sopra',
 'sofreh-st':'è sulla sofreh','gozaashtam':'ho messo','aajil':'ajil (frutta secca e noci)',
 'bokhorid':'mangiate / mangi (Lei)','zemestaan':'inverno',
 'divaan-e':'Divan (libro di poesie) di','yaldaat':'la tua Yalda',
 'yaldaa-ye':'Yalda di','yaldaa-st':'è Yalda','mikhaabim':'dormiamo',
 'mikhaabam':'dormo','mikhunim':'leggiamo','mikhaanim':'leggiamo (formale)',
 'hast':"c'è / è",'migirim':'prendiamo / facciamo','begim':'diciamo',
 'rasmi-e':'è formale','haafez':'Hafez (poeta)','shab-e':'notte di',
})
d['seedVersion'] = 17
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
