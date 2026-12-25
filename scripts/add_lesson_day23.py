#!/usr/bin/env python3
"""Giorno 23 (2027-01-06): in farmacia, noskhe daaram, aggiunta nella
run di venerdi' 2026-12-25 in coda al percorso, senza spostare
date/dayNumber esistenti (progressi intoccabili). Unita' 4
(giorni 22-28, Salute e appuntamenti)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 20 and max(l['dayNumber'] for l in d['lessons']) == 22
frasi = [
 {"finglish":"noskhe daaram, in daru ro daari?","italiano":"ho la ricetta, hai questa medicina?","nota_it":"Noskhe è la ricetta e si presenta per prima, perché in farmacia decide cosa si può comprare: daaram dice che ce l'hai tu, daari chiede se ce l'ha chi sta al banco, stessa radice di avere da due parti del banco.","tts_fa":"نسخه دارم، این دارو رو داری؟","voce":"femminile","registro":"informale","nota_registro":"Ro e daari danno del tu; raa e daarid chiedono la medicina con il Lei, come a una farmacista che non conosci.","variante":{"registro":"formale","finglish":"noskhe daaram, in daru raa daarid?","tts_fa":"نسخه دارم، این دارو را دارید؟","voce":"femminile","italiano":"ho la ricetta, ha questa medicina? (Lei)"}},
 {"finglish":"darukhaane taa saat-e chand baaze?","italiano":"fino a che ora è aperta la farmacia?","nota_it":"Darukhaane unisce daru, medicina, e khaane, casa: la casa della medicina. Taa saat-e chand chiede fino a che ora, con taa che segna il limite, come un orario di chiusura da non mancare.","tts_fa":"داروخانه تا ساعت چند بازه؟","voce":"maschile","registro":"informale","nota_registro":"Baaze è la forma parlata di è aperta; baaz ast la dice per intero, adatta a una domanda cortese al banco o per telefono.","variante":{"registro":"formale","finglish":"darukhaane taa saat-e chand baaz ast?","tts_fa":"داروخانه تا ساعت چند باز است؟","voce":"maschile","italiano":"fino a che ora è aperta la farmacia? (formale)"}},
 {"finglish":"in daru baraaye chiye?","italiano":"a cosa serve questa medicina?","nota_it":"Baraaye, per, più chiye, che cosa è, chiede lo scopo senza giri di parole: è la domanda che chiarisce se la medicina è per la febbre, per la gola o per dormire, prima di prenderla.","tts_fa":"این دارو برای چیه؟","voce":"femminile","registro":"informale","nota_registro":"Chiye è parlato e contratto; chist, che cosa è per intero, suona curato e si usa con il Lei o in un contesto serio.","variante":{"registro":"formale","finglish":"in daru baraaye chist?","tts_fa":"این دارو برای چیست؟","voce":"femminile","italiano":"a cosa serve questa medicina? (formale)"}},
 {"finglish":"ghabl az ghazaa bokhoram yaa ba'desh?","italiano":"la prendo prima di mangiare o dopo?","nota_it":"Ghabl az e ba'd az incorniciano ghazaa, il pasto, come due cartelli prima e dopo: bokhoram è il congiuntivo di chi chiede come fare, e yaa mette le due scelte una contro l'altra.","tts_fa":"قبل از غذا بخورم یا بعدش؟","voce":"maschile","registro":"informale","nota_registro":"Ba'desh attacca dopo in una parola parlata; ba'd az ghazaa ripete il pasto per intero, forma più chiara e curata con il Lei.","variante":{"registro":"formale","finglish":"ghabl az ghazaa bokhoram yaa ba'd az ghazaa?","tts_fa":"قبل از غذا بخورم یا بعد از غذا؟","voce":"maschile","italiano":"la prendo prima di mangiare o dopo? (formale)"}},
 {"finglish":"age khub nashodam, dobaare biaam?","italiano":"se non guarisco, torno di nuovo?","nota_it":"Age apre la condizione e nashodam, non sono diventato, nega il khub, bene, della guarigione: dobaare, di nuovo, con biaam, che io venga, chiede il piano B senza drammi.","tts_fa":"اگه خوب نشدم، دوباره بیام؟","voce":"femminile","registro":"informale","nota_registro":"Age e biaam sono parlate; agar e biaayam dicono la stessa condizione per intero, come parlando con il dottore con il Lei.","variante":{"registro":"formale","finglish":"agar khub nashodam, dobaare biaayam?","tts_fa":"اگر خوب نشدم، دوباره بیایم؟","voce":"femminile","italiano":"se non guarisco, torno di nuovo? (formale)"}},
 {"finglish":"gheymat-e in daru chande?","italiano":"quanto costa questa medicina?","nota_it":"Gheymat-e lega il prezzo alla medicina con l'ezafe, quel -e che cuce i nomi, e chande chiude chiedendo la cifra: la stessa domanda del mercato, qui al banco della farmacia.","tts_fa":"قیمت این دارو چنده؟","voce":"maschile","registro":"informale","nota_registro":"Chande è la forma parlata; chand ast chiede il prezzo per intero, cortese con chi non conosci.","variante":{"registro":"formale","finglish":"gheymat-e in daru chand ast?","tts_fa":"قیمت این دارو چند است؟","voce":"maschile","italiano":"quanto costa questa medicina? (formale)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-06","dayNumber":23,"topic":"In farmacia: noskhe daaram",
 "content":{
  "titolo_it":"In farmacia con Elham farmacista",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"salaam Francesco, noskhe daari?","italiano":"Ciao Francesco, hai la ricetta?","tts_fa":"سلام فرانچسکو، نسخه داری؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"salaam Elham, aare, noskhe daaram. in daru ro daari?","italiano":"Ciao Elham, sì, ho la ricetta. Hai questa medicina?","tts_fa":"سلام الهام، آره، نسخه دارم. این دارو رو داری؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aare, daaram. ruzi do baar bokhor, ba'd az ghazaa.","italiano":"Sì, ce l'ho. Prendila due volte al giorno, dopo mangiare.","tts_fa":"آره، دارم. روزی دو بار بخور، بعد از غذا.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"pas ghabl az ghazaa bokhoram yaa ba'desh?","italiano":"Quindi la prendo prima di mangiare o dopo?","tts_fa":"پس قبل از غذا بخورم یا بعدش؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"ba'desh, baa yek livaan aab.","italiano":"Dopo, con un bicchiere d'acqua.","tts_fa":"بعدش، با یک لیوان آب.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"gheymat-e in daru chande?","italiano":"Quanto costa questa medicina?","tts_fa":"قیمت این دارو چنده؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"darukhaane taa saat-e dah baaze. age khub nashodi, dobaare biaa.","italiano":"La farmacia è aperta fino alle dieci. Se non guarisci, torna di nuovo.","tts_fa":"داروخانه تا ساعت ده بازه. اگه خوب نشدی، دوباره بیا.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"merci, age khub nashodam dobaare miaam.","italiano":"Grazie, se non guarisco torno di nuovo.","tts_fa":"مرسی، اگه خوب نشدم دوباره میام.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham fa la farmacista e non la conosci: dille con il Lei che hai la ricetta e chiedi se ha la medicina.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"salaam, befarmayid?","italiano":"Buongiorno, mi dica?","tts_fa":"سلام، بفرمایید؟"},
    "opzioni":[
     {"finglish":"salaam, noskhe daaram, in daru raa daarid?","italiano":"Buongiorno, ho la ricetta, ha questa medicina? (Lei)","nota_it":"Noskhe daaram presenta la ricetta e raa con daarid porta il Lei fino in fondo alla frase: è la richiesta completa e cortese al banco.","tts_fa":"سلام، نسخه دارم، این دارو را دارید؟","reazione":{"nome":"Elham","genere":"femminile","finglish":"chashm, in daru hast.","italiano":"Certo, questa medicina c'è.","tts_fa":"چشم، این دارو هست."}},
     {"finglish":"salaam, in daru hast?","italiano":"Buongiorno, c'è questa medicina?","nota_it":"Hast chiede se la medicina esiste senza dare né del tu né del Lei: funziona, e aggiungendo noskhe daaram la farmacista sa subito che hai la ricetta.","tts_fa":"سلام، این دارو هست؟","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"aare, hast. noskhe daari?","italiano":"Sì, c'è. Hai la ricetta?","tts_fa":"آره، هست. نسخه داری؟"}},
     {"finglish":"salaam, noskhe daaram, in daru ro daari?","italiano":"Ciao, ho la ricetta, hai questa medicina?","nota_it":"Il significato è quello giusto, ma ro e daari danno del tu: tra amici è perfetto, con una farmacista che non conosci servono raa e daarid.","tts_fa":"سلام، نسخه دارم، این دارو رو داری؟","reazione":{"nome":"Elham","genere":"femminile","finglish":"baa man daarid begu!","italiano":"Con me di' daarid!","tts_fa":"با من دارید بگو!"}},
    ]},
   {"situazione_it":"Francesco non ha capito quando prendere la medicina: digli di prenderla dopo mangiare, con un bicchiere d'acqua.",
    "battuta":{"nome":"Francesco","genere":"maschile","finglish":"ghabl az ghazaa bokhoram yaa ba'desh?","italiano":"La prendo prima di mangiare o dopo?","tts_fa":"قبل از غذا بخورم یا بعدش؟"},
    "opzioni":[
     {"finglish":"ba'd az ghazaa bokhor, baa yek livaan aab.","italiano":"Prendila dopo mangiare, con un bicchiere d'acqua.","nota_it":"Ba'd az ghazaa sceglie il momento giusto e baa yek livaan aab aggiunge il come: la risposta chiude entrambe le domande, quando e con che cosa.","tts_fa":"بعد از غذا بخور، با یک لیوان آب.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"chashm, merci Elham!","italiano":"Certo, grazie Elham!","tts_fa":"چشم، مرسی الهام!"}},
     {"finglish":"ba'desh bokhor.","italiano":"Prendila dopo.","nota_it":"Ba'desh da solo sceglie già il momento giusto in due parole: naturale e chiaro, e con baa yek livaan aab l'indicazione diventa completa.","tts_fa":"بعدش بخور.","accettabile":True,"reazione":{"nome":"Francesco","genere":"maschile","finglish":"khube, merci!","italiano":"Va bene, grazie!","tts_fa":"خوبه، مرسی!"}},
     {"finglish":"ghabl az ghazaa bokhor va bekhaab.","italiano":"Prendila prima di mangiare e dormi.","nota_it":"Ghabl az ghazaa sceglie il momento opposto a quello indicato e bekhaab, dormi, cambia discorso: il significato va contro la situazione.","tts_fa":"قبل از غذا بخور و بخواب.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"e'? ba'desh yaa ghabl?","italiano":"Eh? Dopo o prima?","tts_fa":"اه؟ بعدش یا قبل؟"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Al banco della farmacia: noskhe daaram per la ricetta, baraaye chiye per chiedere a cosa serve, ghabl az ghazaa e ba'desh per il prima e il dopo, age khub nashodam per il piano B. Con il Lei le forme si allungano: daarid, baaz ast, chist, agar e biaayam, chand ast."},
  "cultura":{"titolo_it":"Darukhaane-ye shabaaneruzi: la farmacia che non dorme",
   "testo_it":"In molte città persiane, quando la febbre arriva di notte, si cerca la darukhaane-ye shabaaneruzi, la farmacia aperta giorno e notte: il cartello luminoso si vede da lontano e dentro c'è sempre qualcuno sveglio. La noskhe, la ricetta, si consegna al banco e la medicina arriva con le indicazioni dette a voce, ruzi do baar, ba'd az ghazaa, ripetute piano perché chi sta male capisca bene. Chi accompagna il malato spesso resta a casa a preparare il chaai: la cura è un lavoro di squadra, tra farmacia, famiglia e riposo.",
   "espressione":{"finglish":"darukhaane-ye shabaaneruzi","italiano":"farmacia aperta giorno e notte","nota_it":"Shabaaneruz unisce shab, notte, e ruz, giorno, in una parola sola, e la -i finale lo rende aggettivo: la farmacia del giorno-e-notte, quella che non chiude mai.","tts_fa":"داروخانه شبانه‌روزی"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"ghabl az ghazaa bokhoram yaa ba'desh","opzioni":["ghabl","az","ghazaa","bokhoram","yaa","ba'desh"],"spiegazione_it":frasi[3]['nota_it'],"tts_fa":frasi[3]['tts_fa'],"voce":frasi[3]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «ho la ricetta, hai questa medicina?»","risposta":frasi[0]['finglish'],"opzioni":[],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[4]['finglish'],"opzioni":[],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
    {"tipo":"speak","consegna_it":"Dillo ad alta voce","risposta":frasi[1]['finglish'],"opzioni":[],"spiegazione_it":frasi[1]['nota_it'],"tts_fa":frasi[1]['tts_fa'],"voce":frasi[1]['voce']},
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
 'noskhe':'ricetta','darukhaane':'farmacia','darukhaane-ye':'farmacia di',
 'chiye':'che cosa è / a cosa serve','chist':'che cosa è (formale)',
 'ghabl':'prima','ba\'desh':'dopo (di esso)','dobaare':'di nuovo',
 'biaam':'che io venga / torno','biaayam':'che io venga (formale)',
 'biaa':'vieni / torna','miaam':'vengo / torno',
 'nashodam':'non sono diventato / non guarisco','nashodi':'non sei diventato / non guarisci',
 'livaan':'bicchiere','gheymat-e':'prezzo di',
 'shabaaneruzi':'giorno e notte / 24 ore','shabaaneruz':'giorno e notte',
 'bekhaab':'dormi','saat-e':'ora di / le (orario)',
})
d['seedVersion'] = 21
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
