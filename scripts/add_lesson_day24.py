#!/usr/bin/env python3
"""Giorno 24 (2027-01-07): spostare l'appuntamento, nobat ro avaz konam,
aggiunta nella run di sabato 2026-12-26 in coda al percorso, senza
spostare date/dayNumber esistenti (progressi intoccabili). Unita' 4
(giorni 22-28, Salute e appuntamenti)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 21 and max(l['dayNumber'] for l in d['lessons']) == 23
frasi = [
 {"finglish":"mitoonam nobat ro avaz konam?","italiano":"posso spostare l'appuntamento?","nota_it":"Mitoonam, posso, regge il congiuntivo avaz konam, che io cambi: nobat ro mette l'appuntamento al centro come cosa già fissata da spostare, non da creare da zero.","tts_fa":"می‌تونم نوبت رو عوض کنم؟","voce":"maschile","registro":"informale","nota_registro":"Ro e mitoonam sono parlate; raa e mitavaanam portano la stessa richiesta con il Lei, al banco o per telefono.","variante":{"registro":"formale","finglish":"mitavaanam nobat raa avaz konam?","tts_fa":"می‌توانم نوبت را عوض کنم؟","voce":"maschile","italiano":"posso spostare l'appuntamento? (formale)"}},
 {"finglish":"fardaa saat-e dah baraam khube.","italiano":"domani alle dieci per me va bene.","nota_it":"Baraam attacca per me in una parola parlata e khube chiude con va bene: saat-e dah fissa l'ora proposta, così l'altro deve solo confermare o proporre un'altra ora.","tts_fa":"فردا ساعت ده برام خوبه.","voce":"femminile","registro":"informale","nota_registro":"Baraam e khube sono forme parlate; baraaye man e monaaseb ast dicono la stessa conferma per intero, con il Lei.","variante":{"registro":"formale","finglish":"fardaa saat-e dah baraaye man monaaseb ast.","tts_fa":"فردا ساعت ده برای من مناسب است.","voce":"femminile","italiano":"domani alle dieci per me va bene. (formale)"}},
 {"finglish":"emruz nemitoonam biaam, marizam.","italiano":"oggi non posso venire, sono malato.","nota_it":"Nemitoonam nega il posso e biaam, che io venga, resta al congiuntivo dopo il posso: marizam, sono malato, dà subito il motivo, così la disdetta suona onesta e non scortese.","tts_fa":"امروز نمی‌تونم بیام، مریضم.","voce":"maschile","registro":"informale","nota_registro":"Marizam è parlato e diretto; bimaar hastam dice sono malato per intero e nemitavaanam biaayam completa la forma con il Lei.","variante":{"registro":"formale","finglish":"emruz nemitavaanam biaayam, bimaar hastam.","tts_fa":"امروز نمی‌توانم بیایم، بیمار هستم.","voce":"maschile","italiano":"oggi non posso venire, sono malato. (formale)"}},
 {"finglish":"chand daqiqe baayad montazer bemoonam?","italiano":"quanti minuti devo aspettare?","nota_it":"Chand daqiqe chiede il numero di minuti e baayad, devo, regge montazer bemoonam, che io resti in attesa: montazer è la parola dell'attesa, quella che senti in ogni sala d'aspetto.","tts_fa":"چند دقیقه باید منتظر بمونم؟","voce":"femminile","registro":"informale","nota_registro":"Bemoonam è la forma parlata di resti; bemaanam la dice per intero, adatta a una domanda cortese con il Lei.","variante":{"registro":"formale","finglish":"chand daqiqe baayad montazer bemaanam?","tts_fa":"چند دقیقه باید منتظر بمانم؟","voce":"femminile","italiano":"quanti minuti devo aspettare? (formale)"}},
 {"finglish":"nobat-e ba'di keye?","italiano":"quando è il prossimo appuntamento?","nota_it":"L'ezafe in nobat-e ba'di cuce appuntamento e prossimo in un blocco solo, e keye, quando è contratto, chiude la domanda in due parole: è la frase per uscire sapendo già la prossima data.","tts_fa":"نوبت بعدی کیه؟","voce":"maschile","registro":"informale","nota_registro":"Keye è parlato e contratto; key ast chiede quando per intero, come parlando con il Lei al banco.","variante":{"registro":"formale","finglish":"nobat-e ba'di key ast?","tts_fa":"نوبت بعدی کی است؟","voce":"maschile","italiano":"quando è il prossimo appuntamento? (formale)"}},
 {"finglish":"esm-am ro benevis, lotfan.","italiano":"scrivi il mio nome, per favore.","nota_it":"Esm-am attacca mio a nome con -am, e benevis è l'imperativo di scrivere: lotfan, per favore, ammorbidisce l'ordine e lo rende una richiesta gentile da banco.","tts_fa":"اسمم رو بنویس، لطفاً.","voce":"femminile","registro":"informale","nota_registro":"Benevis dà del tu; benevisid con raa chiede di scrivere con il Lei, come a chi sta alla reception e non conosci.","variante":{"registro":"formale","finglish":"esm-am raa benevisid, lotfan.","tts_fa":"اسمم را بنویسید، لطفاً.","voce":"femminile","italiano":"scriva il mio nome, per favore. (Lei)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-07","dayNumber":24,"topic":"Spostare l'appuntamento: nobat ro avaz konam",
 "content":{
  "titolo_it":"Alla reception con Elham",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"salaam Francesco, emruz nobat daari?","italiano":"Ciao Francesco, oggi hai un appuntamento?","tts_fa":"سلام فرانچسکو، امروز نوبت داری؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"salaam Elham, aare, vali emruz nemitoonam biaam, marizam.","italiano":"Ciao Elham, sì, ma oggi non posso venire, sono malato.","tts_fa":"سلام الهام، آره، ولی امروز نمی‌تونم بیام، مریضم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aakh, khub sho zud! mitooni nobat ro avaz koni?","italiano":"Oh, guarisci presto! Puoi spostare l'appuntamento?","tts_fa":"آخ، خوب شو زود! می‌تونی نوبت رو عوض کنی؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"aare, mitoonam nobat ro avaz konam. fardaa saat-e dah baraam khube.","italiano":"Sì, posso spostare l'appuntamento. Domani alle dieci per me va bene.","tts_fa":"آره، می‌تونم نوبت رو عوض کنم. فردا ساعت ده برام خوبه.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"khube, esm-et ro benevisam. fardaa dah daqiqe montazer bemoon.","italiano":"Va bene, scrivo il tuo nome. Domani aspetta dieci minuti.","tts_fa":"خوبه، اسمت رو بنویسم. فردا ده دقیقه منتظر بمون.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"pas chand daqiqe baayad montazer bemoonam?","italiano":"Quindi quanti minuti devo aspettare?","tts_fa":"پس چند دقیقه باید منتظر بمونم؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"dah daqiqe. nobat-e ba'di ham fardaa saat-e dah-e.","italiano":"Dieci minuti. Il prossimo appuntamento è domani alle dieci.","tts_fa":"ده دقیقه. نوبت بعدی هم فردا ساعت دهه.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"merci Elham, fardaa miaam.","italiano":"Grazie Elham, domani vengo.","tts_fa":"مرسی الهام، فردا میام.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham fa la reception e non la conosci: chiedile con il Lei se puoi spostare l'appuntamento.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"salaam, befarmayid?","italiano":"Buongiorno, mi dica?","tts_fa":"سلام، بفرمایید؟"},
    "opzioni":[
     {"finglish":"salaam, mitavaanam nobat raa avaz konam?","italiano":"Buongiorno, posso spostare l'appuntamento? (formale)","nota_it":"Mitavaanam e raa portano il Lei in tutta la frase e avaz konam dice che cosa vuoi cambiare: è la richiesta completa e cortese alla reception.","tts_fa":"سلام، می‌توانم نوبت را عوض کنم؟","reazione":{"nome":"Elham","genere":"femminile","finglish":"bale, fardaa saat-e dah monaaseb ast?","italiano":"Sì, domani alle dieci va bene?","tts_fa":"بله، فردا ساعت ده مناسب است؟"}},
     {"finglish":"salaam, nobat raa avaz konam?","italiano":"Buongiorno, sposto l'appuntamento?","nota_it":"Avaz konam da solo, che io cambi, propone già lo spostamento senza dare del tu né del Lei: funziona, e con mitavaanam la richiesta diventa più cortese.","tts_fa":"سلام، نوبت را عوض کنم؟","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"bale, avaz konid.","italiano":"Sì, lo sposti pure.","tts_fa":"بله، عوض کنید."}},
     {"finglish":"salaam, mitoonam nobat ro avaz konam?","italiano":"Ciao, posso spostare l'appuntamento?","nota_it":"Il significato è quello giusto, ma mitoonam e ro sono forme parlate da tu: tra amici sono perfette, con una reception che non conosci servono mitavaanam e raa.","tts_fa":"سلام، می‌تونم نوبت رو عوض کنم؟","reazione":{"nome":"Elham","genere":"femminile","finglish":"baa man mitavaanam begu!","italiano":"Con me di' mitavaanam!","tts_fa":"با من می‌توانم بگو!"}},
    ]},
   {"situazione_it":"Francesco è arrivato in anticipo: digli di aspettare dieci minuti.",
    "battuta":{"nome":"Francesco","genere":"maschile","finglish":"chand daqiqe baayad montazer bemoonam?","italiano":"Quanti minuti devo aspettare?","tts_fa":"چند دقیقه باید منتظر بمونم؟"},
    "opzioni":[
     {"finglish":"dah daqiqe montazer bemoon.","italiano":"Aspetta dieci minuti.","nota_it":"Dah daqiqe dà la misura esatta e montazer bemoon, resta in attesa, risponde senza giri: Francesco sa subito quanto manca al suo turno.","tts_fa":"ده دقیقه منتظر بمون.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"chashm, montazer mimoonam.","italiano":"Certo, aspetto.","tts_fa":"چشم، منتظر می‌مونم."}},
     {"finglish":"montazer bemoon, zud nobat-et mishe.","italiano":"Aspetta, presto è il tuo turno.","nota_it":"Montazer bemoon chiede già l'attesa giusta e zud, presto, rassicura: naturale e gentile, e con dah daqiqe l'indicazione diventa precisa.","tts_fa":"منتظر بمون، زود نوبتت می‌شه.","accettabile":True,"reazione":{"nome":"Francesco","genere":"maschile","finglish":"khube, merci!","italiano":"Va bene, grazie!","tts_fa":"خوبه، مرسی!"}},
     {"finglish":"dah daqiqe bekhaab va biaa.","italiano":"Dormi dieci minuti e vieni.","nota_it":"Bekhaab, dormi, cambia completamente discorso: Francesco deve restare sveglio in sala d'aspetto, non andare a dormire.","tts_fa":"ده دقیقه بخواب و بیا.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"e'? montazer bemoonam yaa bekhaabam?","italiano":"Eh? Aspetto o dormo?","tts_fa":"اه؟ منتظر بمونم یا بخوابم؟"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Gestire un appuntamento: mitoonam nobat ro avaz konam per spostarlo, baraam khube per confermare l'ora, nemitoonam biaam con marizam per disdire con il motivo, chand daqiqe montazer bemoonam per l'attesa, nobat-e ba'di keye per la prossima data. Con il Lei le forme si allungano: mitavaanam, raa, monaaseb ast, bimaar hastam, bemaanam, key ast, benevisid."},
  "cultura":{"titolo_it":"Nobat-e shomaa-st: è il suo turno",
   "testo_it":"In una sala d'aspetto persiana il nobat, il turno, si rispetta con calma: si arriva, si saluta, spesso si offre un chaai a chi aspetta, e quando chiamano il tuo nome senti nobat-e shomaa-st, è il suo turno. Spostare un appuntamento con cortesia, dando il motivo e proponendo già un'altra ora, è molto apprezzato: chi sta alla reception deve riorganizzare la giornata di tutti, e una frase chiara come fardaa saat-e dah baraam khube le rende il lavoro facile. L'attesa, montazer, non è tempo perso: è il momento delle chiacchiere e del tè.",
   "espressione":{"finglish":"nobat-e shomaa-st","italiano":"è il suo turno","nota_it":"Shomaa è il Lei e -st, è contratto, chiude la frase: il turno è suo, detto con rispetto a chi aspetta da un po' e finalmente viene chiamato.","tts_fa":"نوبت شماست"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"mitoonam nobat ro avaz konam","opzioni":["mitoonam","nobat","ro","avaz","konam"],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «oggi non posso venire, sono malato.»","risposta":frasi[2]['finglish'],"opzioni":[],"spiegazione_it":frasi[2]['nota_it'],"tts_fa":frasi[2]['tts_fa'],"voce":frasi[2]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[3]['finglish'],"opzioni":[],"spiegazione_it":frasi[3]['nota_it'],"tts_fa":frasi[3]['tts_fa'],"voce":frasi[3]['voce']},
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
 'mitoonam':'posso','mitavaanam':'posso (formale)','mitooni':'puoi',
 'nemitoonam':'non posso','nemitavaanam':'non posso (formale)',
 'avaz':'cambio / spostamento','konam':'che io faccia / cambi',
 'koni':'che tu faccia / cambi','konid':'faccia / cambi (Lei)',
 'baraam':'per me','monaaseb':'adatto / va bene',
 'marizam':'sono malato','bimaar':'malato','hastam':'sono',
 'daqiqe':'minuto','montazer':'in attesa','bemoonam':'che io resti',
 'bemaanam':'che io resti (formale)','bemoon':'resta / aspetta',
 'mimoonam':'resto / aspetto','ba\'di':'prossimo','keye':'quando è',
 'esm-am':'il mio nome','esm-et':'il tuo nome','benevis':'scrivi',
 'benevisid':'scriva (Lei)','benevisam':'che io scriva / scrivo',
 'aakh':'oh / ahi','sho':'diventa / guarisci','zud':'presto',
 'nobat-e':'appuntamento di / turno di','nobat-et':'il tuo turno',
 'shomaa-st':'è il suo (Lei)','dah-e':'è alle dieci','mishe':'diventa / sarà',
 'bekhaabam':'che io dorma',
})
d['seedVersion'] = 22
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
