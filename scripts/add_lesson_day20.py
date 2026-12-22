#!/usr/bin/env python3
"""Giorno 20 (2027-01-03): Se... allora, age (parlato) e agar (formale),
aggiunta nella run di martedi' 2026-12-22 in coda al percorso, senza
spostare date/dayNumber esistenti (progressi intoccabili)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 17 and max(l['dayNumber'] for l in d['lessons']) == 19
frasi = [
 {"finglish":"age baaraan biad, khune mimunim","italiano":"se piove, restiamo a casa","nota_it":"Age apre la condizione nel parlato, come il nostro se, e dopo age il verbo va nella forma del congiuntivo: biad, venga, non miyaad. Baaraan è la pioggia e mimunim è restiamo, da munda.","tts_fa":"اگه بارون بیاد، خونه می‌مونیم","voce":"femminile","registro":"informale","nota_registro":"Age e khune sono le forme parlate; agar e khaane sono le stesse parole dette per intero, da registro curato.","variante":{"registro":"formale","finglish":"agar baaraan biyaayad, dar khaane mimaanim","tts_fa":"اگر باران بیاید، در خانه می‌مانیم","voce":"femminile"}},
 {"finglish":"age vaght daari, be man zang bezan","italiano":"se hai tempo, chiamami","nota_it":"Vaght è il tempo a disposizione e zang bezan, letteralmente fai squillare, è il modo quotidiano per dire chiamami al telefono: bezan è l'imperativo di zadan, colpire.","tts_fa":"اگه وقت داری، به من زنگ بزن","voce":"maschile","registro":"informale","nota_registro":"Daari e bezan danno del tu; con il Lei diventano daarid e bezanid, e age si allunga in agar.","variante":{"registro":"formale","finglish":"agar vaght daarid, be man zang bezanid","tts_fa":"اگر وقت دارید، به من زنگ بزنید","voce":"maschile","italiano":"se Lei ha tempo, mi chiami"}},
 {"finglish":"age mikhaai, baa ham chaai bokhorim","italiano":"se vuoi, beviamo il tè insieme","nota_it":"Bokhorim è la forma noi dell'invito, beviamo, la stessa che si usa per proporre qualcosa senza imporla: dopo age mikhaai, se vuoi, la proposta resta leggera e cortese.","tts_fa":"اگه می‌خوای، با هم چای بخوریم","voce":"femminile","registro":"informale","nota_registro":"Mikhaai è il vuoi del tu e bokhorim il beviamo parlato; mikhaahid e benushim, da nushidan, sono le forme curate.","variante":{"registro":"formale","finglish":"agar mikhaahid, baa ham chaai benushim","tts_fa":"اگر می‌خواهید، با هم چای بنوشیم","voce":"femminile","italiano":"se Lei vuole, beviamo il tè insieme"}},
 {"finglish":"age fardaa havaa khub baashe, miraam baazaar","italiano":"se domani il tempo è bello, vado al bazaar","nota_it":"Baashe è sia, il congiuntivo di budan: dopo age anche il verbo essere cambia forma, perché il bel tempo di domani è un'ipotesi, non un fatto. Havaa è il tempo atmosferico.","tts_fa":"اگه فردا هوا خوب باشه، می‌رم بازار","voce":"maschile","registro":"informale","nota_registro":"Baashe e miraam sono parlate; baashad e miravam, con be davanti alla meta, sono le forme per intero.","variante":{"registro":"formale","finglish":"agar fardaa havaa khub baashad, be baazaar miravam","tts_fa":"اگر فردا هوا خوب باشد، به بازار می‌روم","voce":"maschile"}},
 {"finglish":"age nemifahmi, be man begu","italiano":"se non capisci, dimmelo","nota_it":"Nemifahmi è non capisci, con ne- che nega davanti a mifahmi: è la frase che salva ogni conversazione, perché invita l'altro a fermarti invece di annuire senza aver capito.","tts_fa":"اگه نمی‌فهمی، به من بگو","voce":"femminile","registro":"informale","nota_registro":"Nemifahmi e begu danno del tu; con il Lei la desinenza -id chiude entrambi i verbi, nemifahmid e beguyid.","variante":{"registro":"formale","finglish":"agar nemifahmid, be man beguyid","tts_fa":"اگر نمی‌فهمید، به من بگویید","voce":"femminile","italiano":"se Lei non capisce, me lo dica"}},
 {"finglish":"age aamaade-i, berim","italiano":"se sei pronto, andiamo","nota_it":"Aamaade-i è sei pronto, con la -i del tu attaccata all'aggettivo, e berim, andiamo, chiude la condizione con una proposta: due pezzi brevi che insieme fanno partire il gruppo.","tts_fa":"اگه آماده‌ای، بریم","voce":"maschile","registro":"informale","nota_registro":"La -i attaccata è il sei parlato; hastid lo dice per intero con il Lei, e berim diventa beravim.","variante":{"registro":"formale","finglish":"agar aamaade hastid, beravim","tts_fa":"اگر آماده هستید، برویم","voce":"maschile","italiano":"se Lei è pronto, andiamo"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-03","dayNumber":20,"topic":"Se… allora: age e agar",
 "content":{
  "titolo_it":"Piani con Elham: se piove, se hai tempo",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"fardaa havaa chetore, Francesco?","italiano":"Domani com'è il tempo, Francesco?","tts_fa":"فردا هوا چطوره، فرانچسکو؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"age khub baashe, berim baazaar.","italiano":"Se è bello, andiamo al bazaar.","tts_fa":"اگه خوب باشه، بریم بازار.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"va age baaraan biad?","italiano":"E se piove?","tts_fa":"و اگه بارون بیاد؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"age baaraan biad, khune mimunim va chaai mikhorim.","italiano":"Se piove, restiamo a casa e beviamo il tè.","tts_fa":"اگه بارون بیاد، خونه می‌مونیم و چای می‌خوریم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aali-e! age vaght daari, be man zang bezan.","italiano":"Perfetto! Se hai tempo, chiamami.","tts_fa":"عالیه! اگه وقت داری، به من زنگ بزن.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"haatman. age aamaade-i, berim!","italiano":"Di sicuro. Se sei pronta, andiamo!","tts_fa":"حتماً. اگه آماده‌ای، بریم!","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"age khodaa bekhaad, fardaa mibinim ham ro.","italiano":"Se Dio vuole, domani ci vediamo.","tts_fa":"اگه خدا بخواد، فردا می‌بینیم هم رو.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham chiede cosa fate se hai tempo: proponi il bazaar insieme.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"age vaght daari, chi kaar mikonim?","italiano":"Se hai tempo, cosa facciamo?","tts_fa":"اگه وقت داری، چی کار می‌کنیم؟"},
    "opzioni":[
     {"finglish":"age vaght daaram, baa ham berim baazaar.","italiano":"Se ho tempo, andiamo insieme al bazaar.","nota_it":"Age con daaram tiene la condizione aperta, come nella domanda: è il piano detto per intero, condizione più proposta, ed è così che si risponde a un age.","tts_fa":"اگه وقت دارم، با هم بریم بازار.","reazione":{"nome":"Elham","genere":"femminile","finglish":"aali-e, berim!","italiano":"Perfetto, andiamo!","tts_fa":"عالیه، بریم!"}},
     {"finglish":"berim baazaar!","italiano":"Andiamo al bazaar!","nota_it":"La proposta arriva chiara e naturale: ripetendo anche la condizione, age vaght daaram, mostri di aver raccolto il se della domanda.","tts_fa":"بریم بازار!","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"khube, berim!","italiano":"Va bene, andiamo!","tts_fa":"خوبه، بریم!"}},
     {"finglish":"na, hich vaght nadaaram.","italiano":"No, non ho mai tempo.","nota_it":"Nadaaram è non ho e hich vaght rafforza in mai: il significato chiude ogni piano, mentre Elham stava aprendo una possibilità con age.","tts_fa":"نه، هیچ وقت ندارم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"e'? hich vaght?","italiano":"Eh? Mai?","tts_fa":"اه؟ هیچ وقت؟"}},
    ]},
   {"situazione_it":"Devi dire al professore, con il Lei: se ha tempo, mi chiami.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"baraaye ostaad chi begim?","italiano":"Per il professore cosa diciamo?","tts_fa":"برای استاد چی بگیم؟"},
    "opzioni":[
     {"finglish":"agar vaght daarid, be man zang bezanid.","italiano":"Se Lei ha tempo, mi chiami.","nota_it":"Agar, daarid e bezanid portano tutti il Lei: la condizione formale si riconosce da queste tre forme per intero, ed è la cortesia giusta verso un professore.","tts_fa":"اگر وقت دارید، به من زنگ بزنید.","reazione":{"nome":"Elham","genere":"femminile","finglish":"aali-e, merci!","italiano":"Perfetto, grazie!","tts_fa":"عالیه، مرسی!"}},
     {"finglish":"agar mikhaahid, be man zang bezanid.","italiano":"Se Lei vuole, mi chiami.","nota_it":"Agar e bezanid tengono il Lei, quindi la frase funziona: con vaght daarid la condizione parla del tempo a disposizione, proprio come chiedeva la situazione.","tts_fa":"اگر می‌خواهید، به من زنگ بزنید.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"khube, rasmi-e!","italiano":"Va bene, è formale!","tts_fa":"خوبه، رسمیه!"}},
     {"finglish":"age vaght daari, be man zang bezan.","italiano":"Se hai tempo, chiamami.","nota_it":"Il significato è quello giusto, ma age, daari e bezan danno del tu: tra amici è perfetto, con il professore servono agar e le desinenze -id.","tts_fa":"اگه وقت داری، به من زنگ بزن.","reazione":{"nome":"Elham","genere":"femminile","finglish":"baa ostaad agar begu!","italiano":"Con il professore di' agar!","tts_fa":"با استاد اگر بگو!"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"La condizione in due mosse: age (parlato) oppure agar (formale) più il verbo in forma congiuntiva — biad, baashe, bekhaad — e poi il piano: khune mimunim, berim, be man zang bezan. Con il Lei cambiano tutte le desinenze: daarid, bezanid, nemifahmid."},
  "cultura":{"titolo_it":"Age khodaa bekhaad: i piani detti con umiltà",
   "testo_it":"In Persia i piani per domani si dicono spesso con una piccola riserva: age khodaa bekhaad, se Dio vuole, oppure enshaallaah. Non è solo religione: è un modo cortese e antico di non dare il futuro per scontato, tra pioggia che può arrivare e tempo che può mancare. Sentirai Elham aggiungerlo a un appuntamento come un sorriso: il piano c'è, la certezza la decide la vita. Rispondere enshaallaah, o anche solo annuire, mostra che hai capito il tono.",
   "espressione":{"finglish":"age khodaa bekhaad","italiano":"se Dio vuole","nota_it":"Bekhaad è voglia, il congiuntivo di khaastan dopo age: la formula accompagna i piani futuri con umiltà e cortesia, come il nostro se tutto va bene.","tts_fa":"اگه خدا بخواد"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"age baaraan biad, khune mimunim","opzioni":["age","baaraan","biad","khune","mimunim"],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «se sei pronto, andiamo»","risposta":frasi[5]['finglish'],"opzioni":[],"spiegazione_it":frasi[5]['nota_it'],"tts_fa":frasi[5]['tts_fa'],"voce":frasi[5]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[1]['finglish'],"opzioni":[],"spiegazione_it":frasi[1]['nota_it'],"tts_fa":frasi[1]['tts_fa'],"voce":frasi[1]['voce']},
    {"tipo":"speak","consegna_it":"Dillo ad alta voce","risposta":frasi[4]['finglish'],"opzioni":[],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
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
 'baaraan':'pioggia','biad':'venga / piova','mimunim':'restiamo',
 'agar':'se (formale)','biyaayad':'venga (formale)','khaane':'casa (formale)',
 'mimaanim':'restiamo (formale)','vaght':'tempo (a disposizione)',
 'zang':'telefonata / squillo','bezan':'chiama / fai','bezanid':'chiamate / chiami (Lei)',
 'mikhaahid':'volete / vuole (Lei)','nemifahmi':'non capisci',
 'nemifahmid':'non capite / non capisce (Lei)','beguyid':'dite / dica (Lei)',
 'aamaade':'pronto/a','aamaade-i':'sei pronto/a','beravim':'andiamo (formale)',
 'bekhaad':'voglia','nadaaram':'non ho','mikonim':'facciamo',
 'enshaallaah':'se Dio vuole',
})
d['seedVersion'] = 18
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
