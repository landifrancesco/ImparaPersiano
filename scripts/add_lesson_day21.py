#!/usr/bin/env python3
"""Giorno 21 (2027-01-04): favori con cortesia, mishe e mituni/mitunid,
aggiunta nella run di mercoledi' 2026-12-23 in coda al percorso, senza
spostare date/dayNumber esistenti (progressi intoccabili). Chiude
l'Unita' 3 (giorni 15-21)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 18 and max(l['dayNumber'] for l in d['lessons']) == 20
frasi = [
 {"finglish":"mishe komakam koni?","italiano":"puoi aiutarmi?","nota_it":"Mishe, letteralmente diventa, apre la richiesta lasciando all'altro la libertà di dire di no: komakam è aiuto a me, con la -am attaccata, e koni è il congiuntivo di kardan dopo mishe.","tts_fa":"می‌شه کمکم کنی؟","voce":"femminile","registro":"informale","nota_registro":"Koni dà del tu; con il Lei la desinenza diventa -id, konid, e il resto della frase non cambia.","variante":{"registro":"formale","finglish":"mishe komakam konid?","tts_fa":"می‌شه کمکم کنید؟","voce":"femminile","italiano":"può aiutarmi? (Lei)"}},
 {"finglish":"mituni in ro baraam tarjome koni?","italiano":"puoi tradurre questo per me?","nota_it":"Mituni è puoi, da tavanestan, e tarjome koni mette insieme il nome traduzione con kardan: molti verbi persiani nascono così, nome più fare. Baraam è per me detto in una parola sola.","tts_fa":"می‌تونی این رو برام ترجمه کنی؟","voce":"maschile","registro":"informale","nota_registro":"Mituni, ro, baraam e koni sono parlate; mitunid, raa, baraaye man e konid dicono la stessa cosa per intero con il Lei.","variante":{"registro":"formale","finglish":"mitunid in raa baraaye man tarjome konid?","tts_fa":"می‌توانید این را برای من ترجمه کنید؟","voce":"maschile","italiano":"può tradurre questo per me? (Lei)"}},
 {"finglish":"age zaahmati nist, dar ro beband","italiano":"se non è disturbo, chiudi la porta","nota_it":"Zaahmat è il disturbo, la fatica che si chiede a qualcuno: age zaahmati nist, se non è un disturbo, ammorbidisce l'imperativo beband, chiudi, perché riconosce il costo del favore.","tts_fa":"اگه زحمتی نیست، در رو ببند","voce":"femminile","registro":"informale","nota_registro":"Age, ro e beband danno del tu; agar, raa e bebandid portano la richiesta al Lei senza perdere la cortesia.","variante":{"registro":"formale","finglish":"agar zaahmati nist, dar raa bebandid","tts_fa":"اگر زحمتی نیست، در را ببندید","voce":"femminile","italiano":"se non è disturbo, chiuda la porta (Lei)"}},
 {"finglish":"lotfan ye kam aaheste-tar harf bezan","italiano":"per favore parla un po' più lentamente","nota_it":"Aaheste è piano, lentamente, e il -tar lo rende comparativo, più lentamente: harf bezan, letteralmente colpisci parola, è il parlato quotidiano per dire parla.","tts_fa":"لطفاً یه کم آهسته‌تر حرف بزن","voce":"maschile","registro":"informale","nota_registro":"Ye kam, harf bezan danno del tu; kami e sohbat konid, da sohbat kardan, conversare, sono le forme curate per il Lei.","variante":{"registro":"formale","finglish":"lotfan kami aaheste-tar sohbat konid","tts_fa":"لطفاً کمی آهسته‌تر صحبت کنید","voce":"maschile","italiano":"per favore parli un po' più lentamente (Lei)"}},
 {"finglish":"mishe ye soal beporsam?","italiano":"posso fare una domanda?","nota_it":"Beporsam è che io chieda, il congiuntivo di porsidan dopo mishe: chiedere il permesso prima della domanda è cortesia pura, perché lascia all'altro il tempo di prepararsi.","tts_fa":"می‌شه یه سؤال بپرسم؟","voce":"femminile","registro":"informale","nota_registro":"Mishe ye è la forma parlata tra amici; ejaaze hast yek, c'è il permesso, alza il registro prima di una domanda a un professore.","variante":{"registro":"formale","finglish":"ejaaze hast yek soal beporsam?","tts_fa":"اجازه هست یک سؤال بپرسم؟","voce":"femminile","italiano":"posso fare una domanda? (con permesso, formale)"}},
 {"finglish":"baayad beram, vali merci az komaket","italiano":"devo andare, ma grazie del tuo aiuto","nota_it":"Komaket è il tuo aiuto, con -et attaccata a komak: ringraziare nominando il favore ricevuto, az komaket, chiude la richiesta con gratitudine precisa invece di un grazie generico.","tts_fa":"باید برم، ولی مرسی از کمکت","voce":"maschile","registro":"informale","nota_registro":"Beram e komaket danno del tu; beravam, komaketaan e mamnunam dicono la stessa gratitudine per intero con il Lei.","variante":{"registro":"formale","finglish":"baayad beravam, vali az komaketaan mamnunam","tts_fa":"باید بروم، ولی از کمکتان ممنونم","voce":"maschile","italiano":"devo andare, ma grazie del Suo aiuto (Lei)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-04","dayNumber":21,"topic":"Favori con cortesia: mishe…?",
 "content":{
  "titolo_it":"Un favore per Elham: chiedere senza pesare",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"Francesco, mishe komakam koni?","italiano":"Francesco, puoi aiutarmi?","tts_fa":"فرانچسکو، می‌شه کمکم کنی؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"chashm! chi kaar konam?","italiano":"Certo! Cosa devo fare?","tts_fa":"چشم! چی کار کنم؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"mituni in ro baraam tarjome koni?","italiano":"Puoi tradurre questo per me?","tts_fa":"می‌تونی این رو برام ترجمه کنی؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"haatman. va age zaahmati nist, dar ro beband, lotfan.","italiano":"Di sicuro. E se non è disturbo, chiudi la porta, per favore.","tts_fa":"حتماً. و اگه زحمتی نیست، در رو ببند، لطفاً.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"chashm. mishe ye soal beporsam?","italiano":"Certo. Posso fare una domanda?","tts_fa":"چشم. می‌شه یه سؤال بپرسم؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"haatman, bepors.","italiano":"Di sicuro, chiedi pure.","tts_fa":"حتماً، بپرس.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"merci az komaket!","italiano":"Grazie del tuo aiuto!","tts_fa":"مرسی از کمکت!","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham ti chiede aiuto: accetta con la cortesia persiana, promettendo l'aiuto.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"mishe komakam koni?","italiano":"Puoi aiutarmi?","tts_fa":"می‌شه کمکم کنی؟"},
    "opzioni":[
     {"finglish":"chashm, haatman komaket mikonam.","italiano":"Certo, ti aiuto di sicuro.","nota_it":"Chashm, letteralmente occhio, promette il favore con calore e komaket mikonam lo conferma: è l'accettazione piena che la cultura del taarof si aspetta.","tts_fa":"چشم، حتماً کمکت می‌کنم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"merci az komaket!","italiano":"Grazie del tuo aiuto!","tts_fa":"مرسی از کمکت!"}},
     {"finglish":"komaket mikonam.","italiano":"Ti aiuto.","nota_it":"La promessa arriva chiara e naturale: con chashm davanti diventa anche calda, perché mostri che il favore non ti pesa.","tts_fa":"کمکت می‌کنم.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"khube, merci!","italiano":"Va bene, grazie!","tts_fa":"خوبه، مرسی!"}},
     {"finglish":"na, hich vaght nadaaram.","italiano":"No, non ho mai tempo.","nota_it":"Nadaaram è non ho e hich vaght rafforza in mai: il significato rifiuta ogni aiuto, mentre la situazione chiedeva di accettare con cortesia.","tts_fa":"نه، هیچ وقت ندارم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"e'? hich vaght?","italiano":"Eh? Mai?","tts_fa":"اه؟ هیچ وقت؟"}},
    ]},
   {"situazione_it":"Devi chiedere al professore, con il Lei, di parlare un po' più lentamente.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"baraaye ostaad chi begim?","italiano":"Per il professore cosa diciamo?","tts_fa":"برای استاد چی بگیم؟"},
    "opzioni":[
     {"finglish":"lotfan kami aaheste-tar sohbat konid.","italiano":"Per favore parli un po' più lentamente. (Lei)","nota_it":"Kami, sohbat e konid portano tutti il Lei: la richiesta resta leggera perché lotfan la apre e il comparativo aaheste-tar chiede solo un po' più di lentezza.","tts_fa":"لطفاً کمی آهسته‌تر صحبت کنید.","reazione":{"nome":"Elham","genere":"femminile","finglish":"aali-e, merci!","italiano":"Perfetto, grazie!","tts_fa":"عالیه، مرسی!"}},
     {"finglish":"lotfan aaheste-tar harf bezanid.","italiano":"Per favore parli più lentamente. (Lei)","nota_it":"Bezanid tiene il Lei, quindi la frase funziona: con kami e sohbat konid il registro sale ancora, proprio come chiedeva la situazione col professore.","tts_fa":"لطفاً آهسته‌تر حرف بزنید.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"khube, rasmi-e!","italiano":"Va bene, è formale!","tts_fa":"خوبه، رسمیه!"}},
     {"finglish":"lotfan ye kam aaheste-tar harf bezan.","italiano":"Per favore parla un po' più lentamente.","nota_it":"Il significato è quello giusto, ma ye kam e bezan danno del tu: tra amici è perfetto, con il professore servono kami e le desinenze -id.","tts_fa":"لطفاً یه کم آهسته‌تر حرف بزن.","reazione":{"nome":"Elham","genere":"femminile","finglish":"baa ostaad konid begu!","italiano":"Con il professore di' konid!","tts_fa":"با استاد کنید بگو!"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Chiedere un favore in tre mosse cortesi: mishe più il congiuntivo (mishe komakam koni?), mituni oppure mitunid più il verbo (mituni tarjome koni?), age zaahmati nist prima dell'imperativo. Con il Lei cambiano le desinenze: konid, mitunid, bebandid, sohbat konid."},
  "cultura":{"titolo_it":"Chashm e zaahmat: il favore detto con taarof",
   "testo_it":"Nella cultura persiana chiedere è un'arte di equilibrio, il taarof: chi chiede ammorbidisce con age zaahmati nist, se non è disturbo, e chi accetta risponde chashm, letteralmente occhio, come dire lo faccio volentieri, sui miei occhi. Il disturbo, zaahmat, si nomina per riconoscerlo, mai per pesarlo sull'altro. Sentirai anche merci az komaket alla fine: ringraziare nominando l'aiuto ricevuto chiude il cerchio della cortesia. Rispondere chashm a un favore piccolo mostra che hai capito il tono, non solo le parole.",
   "espressione":{"finglish":"chashm","italiano":"certo, volentieri (letteralmente: occhio)","nota_it":"Chashm promette il favore con calore: dire occhio significa che lo fai volentieri, come il nostro con piacere detto guardando l'altro negli occhi.","tts_fa":"چشم"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"age zaahmati nist, dar ro beband","opzioni":["age","zaahmati","nist","dar","ro","beband"],"spiegazione_it":frasi[2]['nota_it'],"tts_fa":frasi[2]['tts_fa'],"voce":frasi[2]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «posso fare una domanda?»","risposta":frasi[4]['finglish'],"opzioni":[],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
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
 'komakam':'aiuto a me / aiutami','koni':'fai / faccia (congiuntivo)',
 'mituni':'puoi','mitunid':'potete / può (Lei)','tarjome':'traduzione',
 'baraam':'per me','zaahmati':'un disturbo','beband':'chiudi',
 'bebandid':'chiudete / chiuda (Lei)','aaheste-tar':'più lentamente',
 'harf':'parola / discorso','sohbat':'conversazione','soal':'domanda',
 'beporsam':'che io chieda','ejaaze':'permesso','komaket':'il tuo aiuto',
 'komaketaan':'il Suo aiuto (Lei)','chashm':'certo / volentieri',
 'kaar':'lavoro / cosa da fare','konam':'che io faccia','bepors':'chiedi',
 'mikonam':'faccio','komak':'aiuto','zaahmat':'disturbo / fatica',
})
d['seedVersion'] = 19
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
