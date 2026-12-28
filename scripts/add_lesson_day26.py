#!/usr/bin/env python3
"""Giorno 26 (2027-01-09): esami del sangue, aazmaayesh-e khun naashtaa,
aggiunta nella run di lunedi' 2026-12-28 in coda al percorso, senza
spostare date/dayNumber esistenti (progressi intoccabili). Unita' 4
(giorni 22-28, Salute e appuntamenti)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 23 and max(l['dayNumber'] for l in d['lessons']) == 25
frasi = [
 {"finglish":"baayad naashtaa biaai.","italiano":"devi venire a digiuno.","nota_it":"Naashtaa vuol dire a stomaco vuoto, senza aver mangiato: con baayad, si deve, e biaai, che tu venga, è l'istruzione classica prima di un esame del sangue, detta in tre parole.","tts_fa":"باید ناشتا بیای.","voce":"femminile","registro":"informale","nota_registro":"Biaai dà del tu; biaaid è lo stesso congiuntivo con il Lei, come lo direbbe chi ti prenota l'esame e non ti conosce.","variante":{"registro":"formale","finglish":"baayad naashtaa biaaid.","tts_fa":"باید ناشتا بیایید.","voce":"femminile","italiano":"deve venire a digiuno. (Lei)"}},
 {"finglish":"az sobh chiizi nakhor.","italiano":"dalla mattina non mangiare niente.","nota_it":"Chiizi, qualcosa, con il verbo negativo nakhor diventa niente: in persiano il niente si costruisce negando il qualcosa, e az sobh fissa il momento da cui parte il digiuno.","tts_fa":"از صبح چیزی نخور.","voce":"femminile","registro":"informale","nota_registro":"Nakhor è l'imperativo da tu; nakhorid aggiunge la desinenza del Lei senza cambiare il resto della raccomandazione.","variante":{"registro":"formale","finglish":"az sobh chiizi nakhorid.","tts_fa":"از صبح چیزی نخورید.","voce":"femminile","italiano":"dalla mattina non mangi niente. (Lei)"}},
 {"finglish":"aazmaayesh-e khun daadi?","italiano":"hai fatto l'esame del sangue?","nota_it":"Aazmaayesh è l'esame, khun è il sangue, e daadi, hai dato, chiude la frase: l'esame in persiano si dà, come in italiano si sostiene, e l'ezafe lega esame e sangue.","tts_fa":"آزمایش خون دادی؟","voce":"maschile","registro":"informale","nota_registro":"Daadi chiede a un amico; daadid chiede con il Lei, per esempio a una persona più grande appena uscita dal laboratorio.","variante":{"registro":"formale","finglish":"aazmaayesh-e khun daadid?","tts_fa":"آزمایش خون دادید؟","voce":"maschile","italiano":"ha fatto l'esame del sangue? (Lei)"}},
 {"finglish":"nataayej key aamaade mishe?","italiano":"quando saranno pronti i risultati?","nota_it":"Nataayej, i risultati, è già plurale e aamaade mishe, diventa pronto, resta al singolare come spesso accade con i soggetti non umani: key, quando, apre la domanda sul referto.","tts_fa":"نتایج کی آماده می‌شه؟","voce":"maschile","registro":"informale","nota_registro":"Mishe è il diventa parlato; mishavad è la forma intera e cortese, quella da usare chiedendo i risultati a chi lavora al laboratorio.","variante":{"registro":"formale","finglish":"nataayej key aamaade mishavad?","tts_fa":"نتایج کی آماده می‌شود؟","voce":"maschile","italiano":"quando saranno pronti i risultati? (formale)"}},
 {"finglish":"jawaab ro baram befrest.","italiano":"mandami il referto.","nota_it":"Jawaab, letteralmente risposta, è la parola quotidiana per il referto che arriva dopo un esame: ro marca quel referto preciso e baram, per me, dice a chi deve arrivare.","tts_fa":"جواب رو برام بفرست.","voce":"femminile","registro":"informale","nota_registro":"Ro, baram e befrest sono parlate da tu; raa, baraayam e befrestid portano la stessa richiesta con il Lei, per esempio al laboratorio.","variante":{"registro":"formale","finglish":"jawaab raa baraayam befrestid.","tts_fa":"جواب را برایم بفرستید.","voce":"femminile","italiano":"mi mandi il referto. (Lei)"}},
 {"finglish":"age jawaab aamad, be man khabar bede.","italiano":"se arriva il referto, avvisami.","nota_it":"Age apre la condizione e aamad, è venuto, tratta il referto come qualcosa che arriva: khabar bede, dai notizia, è il modo quotidiano per dire avvisami appena sai qualcosa.","tts_fa":"اگه جواب آمد، به من خبر بده.","voce":"maschile","registro":"informale","nota_registro":"Age e bede danno del tu; agar e bedahid dicono la stessa condizione con il Lei, a chi deve avvisarti e non conosci bene.","variante":{"registro":"formale","finglish":"agar jawaab aamad, be man khabar bedahid.","tts_fa":"اگر جواب آمد، به من خبر بدهید.","voce":"maschile","italiano":"se arriva il referto, mi avvisi. (Lei)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-09","dayNumber":26,"topic":"Gli esami del sangue: aazmaayesh-e khun, naashtaa",
 "content":{
  "titolo_it":"Francesco fa gli esami, Elham spiega il digiuno",
  "dialogo":[
   {"nome":"Francesco","genere":"maschile","finglish":"Elham, fardaa aazmaayesh-e khun daaram.","italiano":"Elham, domani ho l'esame del sangue.","tts_fa":"الهام، فردا آزمایش خون دارم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"baayad naashtaa biaai, Francesco.","italiano":"Devi venire a digiuno, Francesco.","tts_fa":"باید ناشتا بیای، فرانچسکو.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"yaani sobhaane nakhoram?","italiano":"Cioè non devo fare colazione?","tts_fa":"یعنی صبحانه نخورم؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aare, az sobh chiizi nakhor.","italiano":"Sì, dalla mattina non mangiare niente.","tts_fa":"آره، از صبح چیزی نخور.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"baashe. nataayej key aamaade mishe?","italiano":"Va bene. Quando saranno pronti i risultati?","tts_fa":"باشه. نتایج کی آماده می‌شه؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"fardaa. age jawaab aamad, be man khabar bede.","italiano":"Domani. Se arriva il referto, avvisami.","tts_fa":"فردا. اگه جواب آمد، به من خبر بده.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"chashm, jawaab ro barat miferestam.","italiano":"Certo, ti mando il referto.","tts_fa":"چشم، جواب رو برات می‌فرستم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aafiyat baashe, Francesco!","italiano":"Salute, Francesco!","tts_fa":"عافیت باشه، فرانچسکو!","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham fa la reception del laboratorio e non la conosci: chiedile con il Lei quando saranno pronti i risultati.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"salaam, aazmaayesh-e khun daadid?","italiano":"Buongiorno, ha fatto l'esame del sangue?","tts_fa":"سلام، آزمایش خون دادید؟"},
    "opzioni":[
     {"finglish":"bale, nataayej key aamaade mishavad?","italiano":"Sì, quando saranno pronti i risultati? (formale)","nota_it":"Mishavad è la forma intera e cortese di diventa: la domanda resta allo stesso livello di daadid, il Lei usato da Elham, e chiede esattamente la data del referto.","tts_fa":"بله، نتایج کی آماده می‌شود؟","reazione":{"nome":"Elham","genere":"femminile","finglish":"fardaa aamaade mishavad.","italiano":"Saranno pronti domani.","tts_fa":"فردا آماده می‌شود."}},
     {"finglish":"bale, jawaab key aamaade mishe?","italiano":"Sì, quando sarà pronto il referto?","nota_it":"Jawaab, il referto, al posto di nataayej chiede la stessa cosa e si capisce subito: con mishavad la domanda diventa pienamente cortese.","tts_fa":"بله، جواب کی آماده می‌شه؟","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"fardaa, khabar midam.","italiano":"Domani, la avviso.","tts_fa":"فردا، خبر می‌دم."}},
     {"finglish":"aare, nataayej ro befrest.","italiano":"Sì, manda i risultati.","nota_it":"Befrest dà del tu e suona come un ordine: i risultati non sono ancora pronti, quindi prima va chiesto quando arrivano, e con il Lei.","tts_fa":"آره، نتایج رو بفرست.","reazione":{"nome":"Elham","genere":"femminile","finglish":"hanuz aamaade nist!","italiano":"Non sono ancora pronti!","tts_fa":"هنوز آماده نیست!"}},
    ]},
   {"situazione_it":"Francesco ha l'esame domani mattina: digli di venire a digiuno e di non mangiare niente dalla mattina.",
    "battuta":{"nome":"Francesco","genere":"maschile","finglish":"fardaa sobh chi bokhoram?","italiano":"Domani mattina che cosa mangio?","tts_fa":"فردا صبح چی بخورم؟"},
    "opzioni":[
     {"finglish":"baayad naashtaa biaai, az sobh chiizi nakhor.","italiano":"Devi venire a digiuno, dalla mattina non mangiare niente.","nota_it":"Naashtaa nomina il digiuno e chiizi nakhor, non mangiare niente, lo rende concreto: Francesco capisce sia la regola sia che cosa fare domani mattina.","tts_fa":"باید ناشتا بیای، از صبح چیزی نخور.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"baashe, naashtaa miam.","italiano":"Va bene, vengo a digiuno.","tts_fa":"باشه، ناشتا میام."}},
     {"finglish":"sobhaane nakhor, naashtaa biaa.","italiano":"Non fare colazione, vieni a digiuno.","nota_it":"Sobhaane nakhor, non fare colazione, e naashtaa biaa, vieni a digiuno, dicono la stessa preparazione in modo naturale: con az sobh chiizi nakhor il divieto diventa completo.","tts_fa":"صبحانه نخور، ناشتا بیا.","accettabile":True,"reazione":{"nome":"Francesco","genere":"maschile","finglish":"chashm, sobhaane nemikhoram.","italiano":"Certo, non faccio colazione.","tts_fa":"چشم، صبحانه نمی‌خورم."}},
     {"finglish":"sobhaane bokhor va baad biaa.","italiano":"Fai colazione e poi vieni.","nota_it":"Bokhor, mangia, rovescia la preparazione: con la colazione fatta l'esame a digiuno non si può più fare e Francesco dovrebbe rimandarlo.","tts_fa":"صبحانه بخور و بعد بیا.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"e'? baayad naashtaa biaam!","italiano":"Eh? Devo venire a digiuno!","tts_fa":"اه؟ باید ناشتا بیام!"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Gli esami passo passo: baayad naashtaa biaai per il digiuno dovuto, az sobh chiizi nakhor per il niente dalla mattina, aazmaayesh-e khun daadi per chiedere se l'esame è fatto, nataayej key aamaade mishe per i risultati, jawaab ro baram befrest per farti mandare il referto, age jawaab aamad khabar bede per farti avvisare. Con il Lei: biaaid, nakhorid, daadid, mishavad, raa baraayam befrestid, agar e bedahid."},
  "cultura":{"titolo_it":"Naashtaa: la parola del digiuno prima degli esami",
   "testo_it":"Naashtaa è una di quelle parole che in Iran si sentono la sera prima di un esame: chi ti vuole bene ti ricorda naashtaa biaa, vieni a digiuno, e il giorno dopo chiede subito jawaab aamad, è arrivato il referto. La salute si segue in famiglia e tra amici, con telefonate e messaggi, e l'augurio resta aafiyat baashe, che ci sia salute: Elham che aspetta il referto di Francesco fa esattamente questo.",
   "espressione":{"finglish":"naashtaa biaa","italiano":"vieni a digiuno","nota_it":"Naashtaa è a stomaco vuoto e biaa è vieni: due parole che riassumono tutta la preparazione a un esame del sangue, e per questo si ripetono la sera prima come un promemoria affettuoso.","tts_fa":"ناشتا بیا"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"baayad naashtaa biaai","opzioni":["baayad","naashtaa","biaai"],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «mandami il referto.»","risposta":frasi[4]['finglish'],"opzioni":[],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[3]['finglish'],"opzioni":[],"spiegazione_it":frasi[3]['nota_it'],"tts_fa":frasi[3]['tts_fa'],"voce":frasi[3]['voce']},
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
 'naashtaa':'a digiuno / a stomaco vuoto','biaai':'che tu venga',
 'biaaid':'che lei venga (Lei)','chiizi':'qualcosa / niente (con negazione)',
 'nakhorid':'non mangi (Lei)','aazmaayesh-e':'esame di','aazmaayesh':'esame',
 'khun':'sangue','daadi':'hai dato / hai fatto (esame)','daadid':'ha dato / ha fatto (Lei)',
 'nataayej':'risultati','jawaab':'risposta / referto','baram':'per me',
 'baraayam':'per me (formale)','befrest':'manda','befrestid':'mandi (Lei)',
 'aamad':'è arrivato / è venuto','bede':'dai / avvisa','bedahid':'dia / avvisi (Lei)',
 'yaani':'cioè','nakhoram':'che io non mangi','barat':'per te',
 'miferestam':'mando','bokhoram':'che io mangi','miam':'vengo','biaam':'che io venga',
 'nemikhoram':'non mangio','midam':'do / avviso','nist':'non è','baad':'dopo / poi',
})
d['seedVersion'] = 24
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
