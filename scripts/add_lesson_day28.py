#!/usr/bin/env python3
"""Giorno 28 (2027-01-11): in emergenza, komak kon e ambulans mikhaam,
aggiunta nella run di mercoledi' 2026-12-30 in coda al percorso, senza
spostare date/dayNumber esistenti (progressi intoccabili). Chiude
l'Unita' 4 (giorni 22-28, Salute e appuntamenti)."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 25 and max(l['dayNumber'] for l in d['lessons']) == 27
frasi = [
 {"finglish":"komak kon!","italiano":"aiutami!","nota_it":"Komak è l'aiuto e kon, fai, lo trasforma in una richiesta immediata: due parole sole, senza giri, perché in un'emergenza la brevità aiuta chi deve capire e muoversi.","tts_fa":"کمک کن!","voce":"maschile","registro":"informale","nota_registro":"Kon dà del tu a chi ti è vicino; konid chiede lo stesso aiuto con il Lei, a una persona sconosciuta o a chi risponde al telefono.","variante":{"registro":"formale","finglish":"komak konid!","tts_fa":"کمک کنید!","voce":"maschile","italiano":"mi aiuti! (Lei)"}},
 {"finglish":"haalam bad-e.","italiano":"mi sento male.","nota_it":"Haal è come stai, il tuo stato, e -am lo rende mio con -e, è, attaccato in fondo: bad, male, descrive tutto il corpo in una parola, senza dover dire dove duole.","tts_fa":"حالم بده.","voce":"maschile","registro":"informale","nota_registro":"Haalam e bad-e sono le forme parlate attaccate; haal-e man e bad ast dicono la stessa cosa con le parole intere, come si racconta a chi deve aiutarti.","variante":{"registro":"formale","finglish":"haal-e man bad ast.","tts_fa":"حال من بد است.","voce":"maschile","italiano":"mi sento male. (formale)"}},
 {"finglish":"saram gij mire.","italiano":"mi gira la testa.","nota_it":"Gij descrive la testa che gira e mire, va, dice che il giro sta succedendo adesso: saram, la mia testa, è il soggetto, ma in italiano lo sentiamo come un sintomo che ci capita addosso.","tts_fa":"سرم گیج می‌ره.","voce":"maschile","registro":"informale","nota_registro":"Mire è la forma parlata accorciata; miravad la dice intera e più curata, come quando descrivi il sintomo con calma a chi ti sta visitando.","variante":{"registro":"formale","finglish":"saram gij miravad.","tts_fa":"سرم گیج می‌رود.","voce":"maschile","italiano":"mi gira la testa. (formale)"}},
 {"finglish":"baayad be bimaarestaan berim.","italiano":"dobbiamo andare in ospedale.","nota_it":"Bimaarestaan è l'ospedale, parola lunga costruita su bimaar, malato: berim, che andiamo, dopo baayad trasforma la preoccupazione in una decisione presa insieme, senza aspettare.","tts_fa":"باید به بیمارستان بریم.","voce":"femminile","registro":"informale","nota_registro":"Berim è la forma parlata di noi; beravim la dice intera, con lo stesso noi ma in un tono più curato, come in una decisione annunciata con fermezza.","variante":{"registro":"formale","finglish":"baayad be bimaarestaan beravim.","tts_fa":"باید به بیمارستان برویم.","voce":"femminile","italiano":"dobbiamo andare in ospedale. (formale)"}},
 {"finglish":"ambulans mikhaam.","italiano":"mi serve un'ambulanza.","nota_it":"Mikhaam, voglio, qui non è un capriccio ma un bisogno detto chiaro: ambulans è una parola internazionale, uguale quasi ovunque, e proprio per questo in emergenza si capisce subito.","tts_fa":"آمبولانس می‌خوام.","voce":"femminile","registro":"informale","nota_registro":"Mikhaam è la forma parlata; mikhaaham la dice intera e cortese, come si parla a chi risponde al numero di emergenza e deve mandare aiuto.","variante":{"registro":"formale","finglish":"ambulans mikhaaham.","tts_fa":"آمبولانس می‌خواهم.","voce":"femminile","italiano":"mi serve un'ambulanza. (formale)"}},
 {"finglish":"aaraam baash, man injaam.","italiano":"stai tranquillo, sono qui.","nota_it":"Aaraam è la calma e baash, stai, la chiede a chi sta male: man injaam, io sono qui, aggiunge la cosa che conta di più in quei minuti, una persona vicina che non se ne va.","tts_fa":"آرام باش، من اینجام.","voce":"femminile","registro":"informale","nota_registro":"Baash e injaam danno del tu a chi conosci bene; baashid e inja hastam dicono la stessa vicinanza con il Lei, a una persona sconosciuta che sta male.","variante":{"registro":"formale","finglish":"aaraam baashid, man inja hastam.","tts_fa":"آرام باشید، من اینجا هستم.","voce":"femminile","italiano":"stia tranquillo, sono qui. (Lei)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-11","dayNumber":28,"topic":"In emergenza: komak kon, ambulans mikhaam",
 "content":{
  "titolo_it":"A Francesco gira la testa per strada, Elham chiama aiuto",
  "dialogo":[
   {"nome":"Francesco","genere":"maschile","finglish":"Elham, haalam bad-e.","italiano":"Elham, mi sento male.","tts_fa":"الهام، حالم بده.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"chi shode? beshin inja.","italiano":"Che cosa è successo? Siediti qui.","tts_fa":"چی شده؟ بشین اینجا.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"saram gij mire, komak kon.","italiano":"Mi gira la testa, aiutami.","tts_fa":"سرم گیج می‌ره، کمک کن.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aaraam baash, man injaam. aab bokhor.","italiano":"Stai tranquillo, sono qui. Bevi un po' d'acqua.","tts_fa":"آرام باش، من اینجام. آب بخور.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"behtaram, vali haalam bad-e.","italiano":"Sto meglio, ma mi sento male.","tts_fa":"بهترم، ولی حالم بده.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"baayad be bimaarestaan berim. ambulans mikhaam.","italiano":"Dobbiamo andare in ospedale. Mi serve un'ambulanza.","tts_fa":"باید به بیمارستان بریم. آمبولانس می‌خوام.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"zang bezan, lotfan.","italiano":"Chiama, per favore.","tts_fa":"زنگ بزن، لطفاً.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"zang mizanam, to esteraahat kon.","italiano":"Chiamo io, tu riposa.","tts_fa":"زنگ می‌زنم، تو استراحت کن.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham interpreta l'operatrice del numero di emergenza: rispondile con il Lei e chiedi l'ambulanza.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"salaam, kojaa hastid?","italiano":"Buongiorno, dove si trova? (Lei)","tts_fa":"سلام، کجا هستید؟"},
    "opzioni":[
     {"finglish":"lotfan ambulans befrestid, haal-e man bad ast.","italiano":"Mandi un'ambulanza, per favore, mi sento male. (Lei)","nota_it":"Befrestid, mandi, con il Lei e haal-e man bad ast con le parole intere restano cortesi anche in emergenza: Elham, l'operatrice, capisce subito che cosa serve.","tts_fa":"لطفاً آمبولانس بفرستید، حال من بد است.","reazione":{"nome":"Elham","genere":"femminile","finglish":"chashm, ambulans mifrestam.","italiano":"Certo, mando un'ambulanza.","tts_fa":"چشم، آمبولانس می‌فرستم."}},
     {"finglish":"komak mikhaaham, haalam bad-e.","italiano":"Ho bisogno di aiuto, mi sento male.","nota_it":"Mikhaaham, voglio con la forma intera, chiede aiuto in modo naturale e cortese: con ambulans befrestid dici anche che cosa deve arrivare, senza perdere tempo.","tts_fa":"کمک می‌خواهم، حالم بده.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"khub ast, komak mifrestam.","italiano":"Va bene, mando aiuto.","tts_fa":"خوب است، کمک می‌فرستم."}},
     {"finglish":"komak kon, zud baash!","italiano":"Aiutami, sbrigati!","nota_it":"Kon e baash danno del tu a chi non conosci: al telefono con l'operatrice serve il Lei, konid e befrestid, anche quando la paura fa alzare la voce.","tts_fa":"کمک کن، زود باش!","reazione":{"nome":"Elham","genere":"femminile","finglish":"aaraam baashid, lotfan.","italiano":"Stia tranquillo, per favore. (Lei)","tts_fa":"آرام باشید، لطفاً."}},
    ]},
   {"situazione_it":"A Francesco gira la testa e si sente male: fallo sedere e digli che sei qui e chiami l'ambulanza.",
    "battuta":{"nome":"Francesco","genere":"maschile","finglish":"saram gij mire, haalam bad-e.","italiano":"Mi gira la testa, mi sento male.","tts_fa":"سرم گیج می‌ره، حالم بده."},
    "opzioni":[
     {"finglish":"beshin, aaraam baash, man injaam va ambulans mikhaam.","italiano":"Siediti, stai tranquillo, sono qui e chiamo un'ambulanza.","nota_it":"Beshin lo fa sedere subito, aaraam baash e man injaam lo calmano, ambulans mikhaam dice che l'aiuto sta arrivando: tre cose in una frase, nell'ordine giusto.","tts_fa":"بشین، آرام باش، من اینجام و آمبولانس می‌خوام.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"mersi, behtaram.","italiano":"Grazie, sto meglio.","tts_fa":"مرسی، بهترم."}},
     {"finglish":"beshin va aab bokhor, man komak mikonam.","italiano":"Siediti e bevi un po' d'acqua, ti aiuto io.","nota_it":"Beshin e aab bokhor sono la prima cosa da fare e komak mikonam, ti aiuto, rassicura Francesco: con ambulans mikhaam aggiungi anche la chiamata, se non migliora.","tts_fa":"بشین و آب بخور، من کمک می‌کنم.","accettabile":True,"reazione":{"nome":"Francesco","genere":"maschile","finglish":"baashe, aab mikhoram.","italiano":"Va bene, bevo un po' d'acqua.","tts_fa":"باشه، آب می‌خورم."}},
     {"finglish":"boro khune va tanhaa bekhaab.","italiano":"Vai a casa e dormi da solo.","nota_it":"Boro e bekhaab lo mandano via da solo proprio mentre gli gira la testa: chi si sente male va fatto sedere e tenuto vicino, non lasciato andare.","tts_fa":"برو خونه و تنها بخواب.","reazione":{"nome":"Francesco","genere":"maschile","finglish":"na, haalam bad-e!","italiano":"No, mi sento male!","tts_fa":"نه، حالم بده!","voce":"maschile"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"In emergenza passo passo: komak kon per chiedere aiuto subito, haalam bad-e per dire che ti senti male, saram gij mire per la testa che gira, baayad be bimaarestaan berim per decidere di andare in ospedale, ambulans mikhaam per chiedere l'ambulanza, aaraam baash man injaam per calmare chi sta male. Con il Lei: konid, haal-e man bad ast, miravad, beravim, mikhaaham, baashid e inja hastam."},
  "cultura":{"titolo_it":"Il 115 e la calma di chi resta vicino",
   "testo_it":"In Iran il numero per l'emergenza medica è il 115: chi risponde chiede dove sei e che cosa è successo, e le frasi brevi di oggi servono proprio lì, dette con calma e con il Lei. Accanto a chi sta male, intanto, la cosa più iraniana è restare vicini: aaraam baash, man injaam, stai tranquillo, sono qui, è la frase che trasforma la paura in attesa condivisa.",
   "espressione":{"finglish":"aaraam baash, man injaam","italiano":"stai tranquillo, sono qui","nota_it":"Aaraam è la calma e injaam, sono qui, mette la presenza prima di tutto: due pezzi brevi che si dicono piano, vicino, finché l'aiuto non arriva.","tts_fa":"آرام باش، من اینجام"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"saram gij mire","opzioni":["saram","gij","mire"],"spiegazione_it":frasi[2]['nota_it'],"tts_fa":frasi[2]['tts_fa'],"voce":frasi[2]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «mi serve un'ambulanza.»","risposta":frasi[4]['finglish'],"opzioni":[],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[0]['finglish'],"opzioni":[],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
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
 'haalam':'come sto / il mio stato','haal-e':'stato di','bad-e':'è male',
 'gij':'che gira / vertigine','mire':'va','miravad':'va (formale)',
 'bimaarestaan':'ospedale','ambulans':'ambulanza','injaam':'sono qui',
 'mifrestam':'mando','mersi':'grazie (informale)','mikhoram':'mangio / bevo','shode':'successo / diventato',
})
d['seedVersion'] = 26
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
