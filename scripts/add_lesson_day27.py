#!/usr/bin/env python3
"""Giorno 27 (2027-01-10): dal dentista, dandunam dard mikone, aggiunta
nella run di martedi' 2026-12-29 in coda al percorso, senza spostare
date/dayNumber esistenti (progressi intoccabili). Unita' 4 (giorni
22-28, Salute e appuntamenti)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 24 and max(l['dayNumber'] for l in d['lessons']) == 26
frasi = [
 {"finglish":"dandunam dard mikone.","italiano":"mi fa male un dente.","nota_it":"Dandun è il dente detto in fretta, con -am, mio, attaccato in fondo: dard mikone, fa dolore, è la stessa costruzione di saram dard mikone, cambia solo la parte del corpo che duole.","tts_fa":"دندونم درد می‌کنه.","voce":"maschile","registro":"informale","nota_registro":"Dandunam e mikone sono le forme parlate; dandaan-e man e mikonad dicono la stessa cosa con le parole intere, come in una visita raccontata con calma.","variante":{"registro":"formale","finglish":"dandaan-e man dard mikonad.","tts_fa":"دندان من درد می‌کند.","voce":"maschile","italiano":"mi fa male un dente. (formale)"}},
 {"finglish":"baayad pish-e dandunpezeshk beri.","italiano":"devi andare dal dentista.","nota_it":"Pish-e vuol dire presso, da una persona: per il dentista non si va in un posto ma da qualcuno, e dandunpezeshk unisce dandun, dente, e pezeshk, medico, in una parola sola.","tts_fa":"باید پیش دندان‌پزشک بری.","voce":"femminile","registro":"informale","nota_registro":"Beri dà del tu a chi deve andarci; beravid è lo stesso congiuntivo con il Lei, come lo direbbe chi ti consiglia e non ti conosce bene.","variante":{"registro":"formale","finglish":"baayad pish-e dandunpezeshk beravid.","tts_fa":"باید پیش دندان‌پزشک بروید.","voce":"femminile","italiano":"deve andare dal dentista. (Lei)"}},
 {"finglish":"dahaaneto baaz kon.","italiano":"apri la bocca.","nota_it":"Dahaan è la bocca e -eto la rende tua, con il ro parlato attaccato: baaz kon, fai aperto, è l'ordine breve che si sente sulla poltrona del dentista prima di ogni controllo.","tts_fa":"دهنتو باز کن.","voce":"femminile","registro":"informale","nota_registro":"Dahaaneto e kon danno del tu; dahaanetaan raa e konid chiedono la stessa cosa con il Lei, come fa Elham quando interpreta la dentista.","variante":{"registro":"formale","finglish":"dahaanetaan raa baaz konid.","tts_fa":"دهانتان را باز کنید.","voce":"femminile","italiano":"apra la bocca. (Lei)"}},
 {"finglish":"baayad in dandun ro bekeshi?","italiano":"devi estrarre questo dente?","nota_it":"Bekeshi viene da keshidan, tirare: un dente si tira fuori, e in dandun ro indica proprio quel dente lì, quello che duole e che si sta guardando insieme.","tts_fa":"باید این دندون رو بکشی؟","voce":"maschile","registro":"informale","nota_registro":"Bekeshi chiede a un amico dentista; bekeshid chiede con il Lei, a chi ti sta curando e decide se il dente va tolto.","variante":{"registro":"formale","finglish":"baayad in dandaan raa bekeshid?","tts_fa":"باید این دندان را بکشید؟","voce":"maschile","italiano":"deve estrarre questo dente? (Lei)"}},
 {"finglish":"shabhaa masvaak bezan.","italiano":"la sera lavati i denti.","nota_it":"Masvaak è lo spazzolino e bezan, fai, qui vale come usa: il persiano dice fare lo spazzolino, e shabhaa, le sere, trasforma il consiglio in un'abitudine di ogni sera.","tts_fa":"شب‌ها مسواک بزن.","voce":"femminile","registro":"informale","nota_registro":"Bezan è l'imperativo da tu, per un amico o un figlio; bezanid aggiunge la desinenza del Lei, come in un consiglio dato con cortesia.","variante":{"registro":"formale","finglish":"shabhaa masvaak bezanid.","tts_fa":"شب‌ها مسواک بزنید.","voce":"femminile","italiano":"la sera si lavi i denti. (Lei)"}},
 {"finglish":"age dard bishtar shod, zang bezan.","italiano":"se il dolore aumenta, chiama.","nota_it":"Bishtar shod, è diventato di più, descrive il dolore che cresce dopo la visita: zang bezan, fai una telefonata, è la raccomandazione con cui si chiude quasi ogni appuntamento.","tts_fa":"اگه درد بیشتر شد، زنگ بزن.","voce":"maschile","registro":"informale","nota_registro":"Age e bezan danno del tu; agar e bezanid dicono la stessa condizione con il Lei, a chi deve chiamare se il dolore peggiora.","variante":{"registro":"formale","finglish":"agar dard bishtar shod, zang bezanid.","tts_fa":"اگر درد بیشتر شد، زنگ بزنید.","voce":"maschile","italiano":"se il dolore aumenta, chiami. (Lei)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-10","dayNumber":27,"topic":"Dal dentista: dandunam dard mikone",
 "content":{
  "titolo_it":"A Francesco fa male un dente, Elham lo manda dal dentista",
  "dialogo":[
   {"nome":"Francesco","genere":"maschile","finglish":"Elham, dandunam dard mikone.","italiano":"Elham, mi fa male un dente.","tts_fa":"الهام، دندونم درد می‌کنه.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"az key dard mikone?","italiano":"Da quando fa male?","tts_fa":"از کی درد می‌کنه؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"az dishab. kheyli dard daare.","italiano":"Da ieri sera. Fa molto male.","tts_fa":"از دیشب. خیلی درد داره.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"baayad pish-e dandunpezeshk beri.","italiano":"Devi andare dal dentista.","tts_fa":"باید پیش دندان‌پزشک بری.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"mitarsam! age bekeshe chi?","italiano":"Ho paura! E se lo estrae?","tts_fa":"می‌ترسم! اگه بکشه چی؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"natars, avval dahaaneto baaz mikone va negah mikone.","italiano":"Non avere paura, prima ti apre la bocca e guarda.","tts_fa":"نترس، اول دهنتو باز می‌کنه و نگاه می‌کنه.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"baashe, fardaa nobat migiram.","italiano":"Va bene, domani prendo appuntamento.","tts_fa":"باشه، فردا نوبت می‌گیرم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"shab masvaak bezan va esteraahat kon.","italiano":"Stasera lavati i denti e riposa.","tts_fa":"شب مسواک بزن و استراحت کن.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham fa la dentista e non la conosci: ti chiede di aprire la bocca, rispondile con il Lei.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"dahaanetaan raa baaz konid, lotfan.","italiano":"Apra la bocca, per favore. (Lei)","tts_fa":"دهانتان را باز کنید، لطفاً."},
    "opzioni":[
     {"finglish":"bale, dahaanam raa baaz mikonam.","italiano":"Sì, apro la bocca. (formale)","nota_it":"Dahaanam raa, la mia bocca con la marca intera, e mikonam restano allo stesso livello cortese di konid: Elham capisce che sei pronto per il controllo.","tts_fa":"بله، دهانم را باز می‌کنم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"aafarin, in dandaan raa mibinam.","italiano":"Bravo, vedo questo dente.","tts_fa":"آفرین، این دندان را می‌بینم."}},
     {"finglish":"chashm, baaz mikonam.","italiano":"Certo, la apro.","nota_it":"Chashm, certo, e baaz mikonam, la apro, rispondono in modo naturale e cortese: con dahaanam raa la frase dice anche che cosa stai aprendo.","tts_fa":"چشم، باز می‌کنم.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"khub ast, negah mikonam.","italiano":"Bene, guardo.","tts_fa":"خوب است، نگاه می‌کنم."}},
     {"finglish":"dahaaneto baaz kon!","italiano":"Apri tu la bocca!","nota_it":"Dahaaneto e kon danno del tu e rovesciano i ruoli: sulla poltrona è Elham, la dentista, a guardare, e a lei si risponde con il Lei.","tts_fa":"دهنتو باز کن!","reazione":{"nome":"Elham","genere":"femminile","finglish":"man dandunpezeshkam!","italiano":"Sono io la dentista!","tts_fa":"من دندان‌پزشکم!"}},
    ]},
   {"situazione_it":"A Francesco fa molto male un dente: digli che deve andare dal dentista e la sera lavarsi i denti.",
    "battuta":{"nome":"Francesco","genere":"maschile","finglish":"dandunam kheyli dard mikone, chi kaar konam?","italiano":"Mi fa molto male un dente, che cosa faccio?","tts_fa":"دندونم خیلی درد می‌کنه، چی کار کنم؟"},
    "opzioni":[
     {"finglish":"baayad pish-e dandunpezeshk beri, shabhaa ham masvaak bezan.","italiano":"Devi andare dal dentista, e la sera lavati anche i denti.","nota_it":"Pish-e dandunpezeshk beri manda Francesco dalla persona giusta e masvaak bezan aggiunge la cura di ogni sera: consiglio completo, senza aspettare che peggiori.","tts_fa":"باید پیش دندان‌پزشک بری، شب‌ها هم مسواک بزن.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"baashe, fardaa nobat migiram.","italiano":"Va bene, domani prendo appuntamento.","tts_fa":"باشه، فردا نوبت می‌گیرم."}},
     {"finglish":"nobat begir va pish-e dandunpezeshk boro.","italiano":"Prendi appuntamento e vai dal dentista.","nota_it":"Nobat begir, prendi appuntamento, e boro, vai, dicono la stessa cosa in modo naturale: con masvaak bezan il consiglio copre anche le sere a casa.","tts_fa":"نوبت بگیر و پیش دندان‌پزشک برو.","accettabile":True,"reazione":{"nome":"Francesco","genere":"maschile","finglish":"chashm, nobat migiram.","italiano":"Certo, prendo appuntamento.","tts_fa":"چشم، نوبت می‌گیرم."}},
     {"finglish":"chiizi nakhor va taa hafte-ye baad sabr kon.","italiano":"Non mangiare niente e aspetta fino alla settimana prossima.","nota_it":"Sabr kon, aspetta, rimanda tutto di una settimana: un dente che fa molto male non migliora da solo, e Francesco resterebbe senza mangiare e senza cura.","tts_fa":"چیزی نخور و تا هفته‌ی بعد صبر کن.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"na, kheyli dard daare!","italiano":"No, fa troppo male!","tts_fa":"نه، خیلی درد داره!"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Dal dentista passo passo: dandunam dard mikone per dire che un dente duole, baayad pish-e dandunpezeshk beri per mandare qualcuno dal dentista, dahaaneto baaz kon per l'apri la bocca, baayad in dandun ro bekeshi per chiedere se va estratto, shabhaa masvaak bezan per l'abitudine serale, age dard bishtar shod zang bezan per il richiamo se peggiora. Con il Lei: dandaan-e man mikonad, beravid, dahaanetaan raa konid, bekeshid, bezanid, agar e bezanid."},
  "cultura":{"titolo_it":"Masvaak la sera, anche dopo il chai",
   "testo_it":"Il chai della sera, spesso con qualcosa di dolce, chiude la giornata in molte case iraniane: proprio per questo masvaak bezan, lavati i denti, è il promemoria serale che si sente in famiglia, dai genitori ai figli e tra amici che si vogliono bene. Elham che lo ricorda a Francesco, col dente che duole, fa la stessa cosa: prima il dentista, poi la cura di ogni sera.",
   "espressione":{"finglish":"masvaak bezan","italiano":"lavati i denti","nota_it":"Masvaak è lo spazzolino e bezan, fai, lo trasforma in un'azione: due parole che in casa suonano come un augurio di buona notte, dette prima di dormire.","tts_fa":"مسواک بزن"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"dandunam dard mikone","opzioni":["dandunam","dard","mikone"],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «devi andare dal dentista.»","risposta":frasi[1]['finglish'],"opzioni":[],"spiegazione_it":frasi[1]['nota_it'],"tts_fa":frasi[1]['tts_fa'],"voce":frasi[1]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[2]['finglish'],"opzioni":[],"spiegazione_it":frasi[2]['nota_it'],"tts_fa":frasi[2]['tts_fa'],"voce":frasi[2]['voce']},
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
 'dandunam':'il mio dente','dandun':'dente','dandaan':'dente (formale)',
 'dandaan-e':'dente di','beri':'che tu vada','beravid':'che lei vada (Lei)',
 'dandunpezeshk':'dentista','dandunpezeshkam':'sono dentista',
 'dahaaneto':'la tua bocca','dahaanetaan':'la sua bocca (Lei)',
 'dahaanam':'la mia bocca','bekeshi':'che tu estragga / tiri',
 'bekeshid':'che lei estragga (Lei)','bekeshe':'che estragga',
 'masvaak':'spazzolino','shabhaa':'le sere / la sera','dishab':'ieri sera',
 'mitarsam':'ho paura','natars':'non avere paura','avval':'prima',
 'negah':'sguardo / guarda','migiram':'prendo','begir':'prendi',
 'boro':'vai','sabr':'pazienza / aspetta','hafte-ye':'settimana di',
 'mikonam':'faccio','mibinam':'vedo',
})
d['seedVersion'] = 25
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
