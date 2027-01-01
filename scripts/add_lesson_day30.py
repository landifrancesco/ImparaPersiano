#!/usr/bin/env python3
"""Giorno 30 (2027-01-13): a tavola da Elham, ghazaa haazer-e e noosh-e
joonet, aggiunta nella run di venerdi' 2027-01-01 in coda al percorso,
senza spostare date/dayNumber esistenti (progressi intoccabili).
Unita' 5 (giorni 29-35, Casa e ospitalita')."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 27 and max(l['dayNumber'] for l in d['lessons']) == 29
frasi = [
 {"finglish":"ghazaa haazer-e, biaa sar-e sofreh.","italiano":"il cibo è pronto, vieni a tavola.","nota_it":"Sofreh è la tovaglia stesa per il pasto, spesso sul pavimento, e sar-e sofreh vuol dire proprio al suo bordo: chiamare a tavola in persiano è chiamare intorno alla tovaglia, dove tutti arrivano alla stessa altezza.","tts_fa":"غذا حاضره، بیا سر سفره.","voce":"femminile","registro":"informale","nota_registro":"Biaa chiama con il tu chi è di casa; befarmaiid invita con il Lei e lascia all'ospite l'onore di sedersi per primo.","variante":{"registro":"formale","finglish":"ghazaa haazer ast, befarmaiid sar-e sofreh.","tts_fa":"غذا حاضر است، بفرمایید سر سفره.","voce":"femminile","italiano":"il cibo è pronto, venga a tavola. (Lei)"}},
 {"finglish":"ghazaa kheyli khoshmaze-st.","italiano":"il cibo è molto delizioso.","nota_it":"Khoshmaze unisce khosh, piacevole, e maze, sapore: il complimento va al gusto prima che al piatto, e dirlo a chi ha cucinato è quasi un dovere dell'ospite, non una gentilezza in più.","tts_fa":"غذا خیلی خوشمزه‌ست.","voce":"maschile","registro":"informale","nota_registro":"Khoshmaze-st attacca l'è alla parola come si parla in casa; khoshmaze ast lo stacca, più composto, come si conviene davanti a chi si rispetta.","variante":{"registro":"formale","finglish":"ghazaa kheyli khoshmaze ast.","tts_fa":"غذا خیلی خوشمزه است.","voce":"maschile","italiano":"il cibo è molto delizioso. (Lei)"}},
 {"finglish":"bishtar mikhori?","italiano":"ne vuoi ancora?","nota_it":"Bishtar vuol dire di più e la domanda arriva quasi sempre prima che il piatto sia vuoto: offrire il bis è parte dell'ospitalità, e un primo no gentile spesso aspetta solo di essere chiesto una seconda volta.","tts_fa":"بیشتر می‌خوری؟","voce":"femminile","registro":"informale","nota_registro":"Mikhori offre il bis a chi ti è vicino; mikhorid lo offre con il Lei, con la stessa insistenza gentile verso l'ospite onorato.","variante":{"registro":"formale","finglish":"bishtar mikhorid?","tts_fa":"بیشتر می‌خورید؟","voce":"femminile","italiano":"ne vuole ancora? (Lei)"}},
 {"finglish":"ye kam-e dige bokhor.","italiano":"mangia ancora un po'.","nota_it":"Ye kam-e dige, un altro poco, rimpicciolisce la porzione con le parole per renderla accettabile: è il taarof a tavola, dove chi ospita insiste e chi è ospite si lascia convincere volentieri.","tts_fa":"یه کم دیگه بخور.","voce":"femminile","registro":"informale","nota_registro":"Bokhor invita con il tu a prendere ancora; bokhorid invita con il Lei, senza che l'insistenza perda il suo calore.","variante":{"registro":"formale","finglish":"ye kam-e dige bokhorid.","tts_fa":"یه کم دیگه بخورید.","voce":"femminile","italiano":"mangi ancora un po'. (Lei)"}},
 {"finglish":"sir shodam, dastet dard nakone.","italiano":"sono sazio, grazie di cuore.","nota_it":"Sir shodam dice letteralmente sono diventato sazio, con shodam che segna il cambiamento: è il modo onesto per fermare il bis senza spegnere il complimento, che dastet dard nakone rimette subito in piedi.","tts_fa":"سیر شدم، دستت درد نکنه.","voce":"maschile","registro":"informale","nota_registro":"Dastet ringrazia con il tu la mano che ha cucinato; dast-e shomaa ringrazia con il Lei, come si deve a chi ti ha ospitato con rispetto.","variante":{"registro":"formale","finglish":"sir shodam, dast-e shomaa dard nakone.","tts_fa":"سیر شدم، دست شما درد نکنه.","voce":"maschile","italiano":"sono sazio, grazie di cuore. (Lei)"}},
 {"finglish":"noosh-e joonet!","italiano":"buon appetito!","nota_it":"Noosh è ciò che fa bene e joonet è la tua anima, il tuo corpo: augurare che il cibo faccia bene all'anima di chi mangia è più di un buon appetito, è una piccola benedizione detta a tavola.","tts_fa":"نوش جونت!","voce":"femminile","registro":"informale","nota_registro":"Joonet attacca il tuo con il tu in fondo alla parola; joone shomaa allarga l'augurio al Lei, per l'ospite a cui si dà rispetto.","variante":{"registro":"formale","finglish":"noosh-e joone shomaa!","tts_fa":"نوش جان شما!","voce":"femminile","italiano":"buon appetito! (Lei)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-13","dayNumber":30,"topic":"A tavola da Elham: ghazaa haazer-e, noosh-e joonet",
 "content":{
  "titolo_it":"La cena da Elham: sofreh, ghormeh sabzi e il bis",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"ghazaa haazer-e, Francesco! biaa sar-e sofreh.","italiano":"Il cibo è pronto, Francesco! Vieni a tavola.","tts_fa":"غذا حاضره، فرانچسکو! بیا سر سفره.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"bah bah, ghormeh sabzi?","italiano":"Che meraviglia, ghormeh sabzi?","tts_fa":"به به، قورمه سبزی؟","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aare, emshab ghormeh sabzi daaram. bokhor, noosh-e joonet.","italiano":"Sì, stasera ho il ghormeh sabzi. Mangia, buon appetito.","tts_fa":"آره، امشب قورمه سبزی دارم. بخور، نوش جونت.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"ghazaa kheyli khoshmaze-st, dastet dard nakone.","italiano":"Il cibo è molto delizioso, grazie di cuore.","tts_fa":"غذا خیلی خوشمزه‌ست، دستت درد نکنه.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"bishtar mikhori? berenj ham hast.","italiano":"Ne vuoi ancora? C'è anche il riso.","tts_fa":"بیشتر می‌خوری؟ برنج هم هست.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"aare, ye kam-e dige, lotfan.","italiano":"Sì, ancora un po', per favore.","tts_fa":"آره، یه کم دیگه، لطفاً.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"befarmaiid, in ham berenj. ye kam-e dige bokhor.","italiano":"Ecco a te, questo è il riso. Mangia ancora un po'.","tts_fa":"بفرمایید، این هم برنج. یه کم دیگه بخور.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"sir shodam, mersi. ghazaa kheyli khoshmaze bud.","italiano":"Sono sazio, grazie. Il cibo era molto delizioso.","tts_fa":"سیر شدم، مرسی. غذا خیلی خوشمزه بود.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"noosh-e joonet. chaay mikhori?","italiano":"Buon appetito. Vuoi un tè?","tts_fa":"نوش جونت. چای می‌خوری؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"aare, chaay mikhoram. dastet dard nakone.","italiano":"Sì, prendo un tè. Grazie di cuore.","tts_fa":"آره، چای می‌خورم. دستت درد نکنه.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham interpreta una padrona di casa più grande che ti offre il bis con il Lei: dì che sei sazio e ringraziala con il Lei.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"befarmaiid, ye kam-e dige bokhorid.","italiano":"Prego, mangi ancora un po'. (Lei)","tts_fa":"بفرمایید، یه کم دیگه بخورید."},
    "opzioni":[
     {"finglish":"sir shodam, dast-e shomaa dard nakone.","italiano":"Sono sazio, grazie di cuore. (Lei)","nota_it":"Sir shodam ferma il bis con onestà e dast-e shomaa ringrazia con il Lei la mano che ha cucinato: rifiutare così è un complimento, non una chiusura.","tts_fa":"سیر شدم، دست شما درد نکنه.","reazione":{"nome":"Elham","genere":"femminile","finglish":"noosh-e joone shomaa.","italiano":"Buon appetito. (Lei)","tts_fa":"نوش جان شما."}},
     {"finglish":"kheyli mamnunam, sir shodam.","italiano":"Grazie mille, sono sazio.","nota_it":"Kheyli mamnunam e sir shodam dicono gratitudine e sazietà in modo chiaro: dast-e shomaa dard nakone aggiunge il grazie alla mano che ha preparato la cena.","tts_fa":"خیلی ممنونم، سیر شدم.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"befarmaiid, chaay bokhorid.","italiano":"Prego, prenda un tè. (Lei)","tts_fa":"بفرمایید، چای بخورید."}},
     {"finglish":"na, ghazaa khoshmaze nist.","italiano":"No, il cibo non è delizioso.","nota_it":"Khoshmaze nist nega il sapore del piatto davanti a chi lo ha cucinato: a tavola persiana il bis si rifiuta con sir shodam, mai giudicando la cucina.","tts_fa":"نه، غذا خوشمزه نیست.","reazione":{"nome":"Elham","genere":"femminile","finglish":"befarmaiid, ghazaa haazer ast.","italiano":"Prego, il cibo è pronto. (Lei)","tts_fa":"بفرمایید، غذا حاضر است."}},
    ]},
   {"situazione_it":"Elham ti chiede se ne vuoi ancora e c'è anche il riso: accetta ancora un po' con piacere.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"bishtar mikhori? berenj ham hast.","italiano":"Ne vuoi ancora? C'è anche il riso.","tts_fa":"بیشتر می‌خوری؟ برنج هم هست."},
    "opzioni":[
     {"finglish":"aare, ye kam-e dige, lotfan.","italiano":"Sì, ancora un po', per favore.","nota_it":"Ye kam-e dige accetta il bis rimpicciolendolo con le parole, come vuole il taarof: chi ospita insiste, chi è ospite si lascia convincere con un sorriso.","tts_fa":"آره، یه کم دیگه، لطفاً.","reazione":{"nome":"Elham","genere":"femminile","finglish":"befarmaiid, noosh-e joonet.","italiano":"Ecco a te, buon appetito.","tts_fa":"بفرمایید، نوش جونت."}},
     {"finglish":"baashe, bishtar mikhoram.","italiano":"Va bene, ne mangio ancora.","nota_it":"Baashe e bishtar mikhoram accettano il bis in modo diretto e contento: ye kam-e dige aggiunge la piccola danza del taarof che rende l'accettazione più elegante.","tts_fa":"باشه، بیشتر می‌خورم.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"kheyli khub-e, bokhor.","italiano":"Benissimo, mangia.","tts_fa":"خیلی خوبه، بخور."}},
     {"finglish":"na, ghazaa ro dust nadaaram.","italiano":"No, non mi piace questo cibo.","nota_it":"Dust nadaaram dice che il cibo non piace, e a tavola suona come un giudizio su chi ha cucinato: per fermarsi basta sir shodam, con un grazie accanto.","tts_fa":"نه، غذا رو دوست ندارم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"ye kam-e dige bokhor, lotfan.","italiano":"Mangia ancora un po', per favore.","tts_fa":"یه کم دیگه بخور، لطفاً."}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"A tavola, passo passo: ghazaa haazer-e biaa sar-e sofreh per chiamare a tavola, noosh-e joonet per augurare buon appetito, ghazaa kheyli khoshmaze-st per complimentare chi cucina, bishtar mikhori e ye kam-e dige bokhor per offrire il bis, sir shodam dastet dard nakone per fermarsi ringraziando. Con il Lei: befarmaiid sar-e sofreh, khoshmaze ast, mikhorid, bokhorid, dast-e shomaa, joone shomaa."},
  "cultura":{"titolo_it":"La sofreh: la tovaglia che fa la tavola",
   "testo_it":"La sofreh è la tovaglia stesa per il pasto, tradizionalmente sul pavimento o sul tappeto, con i piatti al centro e tutti seduti intorno alla stessa altezza: nessuno è a capotavola, perché la sofreh non ha un capo. Il ghormeh sabzi, stufato di erbe con fagioli e carne, è il piatto di casa per eccellenza, e il suo profumo annuncia la cena prima della chiamata. A tavola il taarof continua: si offre il bis, si insiste con ye kam-e dige, e noosh-e joonet augura che il cibo faccia bene all'anima di chi mangia.",
   "espressione":{"finglish":"noosh-e joonet","italiano":"buon appetito","nota_it":"Noosh, ciò che fa bene, legato a joonet, la tua anima, trasforma un augurio di tavola in una piccola benedizione: che questo cibo ti faccia bene dentro, non solo in bocca.","tts_fa":"نوش جونت"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"ghazaa haazer-e biaa sar-e sofreh","opzioni":["ghazaa","haazer-e","biaa","sar-e","sofreh"],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «sono sazio, grazie di cuore.»","risposta":frasi[4]['finglish'],"opzioni":[],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[5]['finglish'],"opzioni":[],"spiegazione_it":frasi[5]['nota_it'],"tts_fa":frasi[5]['tts_fa'],"voce":frasi[5]['voce']},
    {"tipo":"speak","consegna_it":"Dillo ad alta voce","risposta":frasi[2]['finglish'],"opzioni":[],"spiegazione_it":frasi[2]['nota_it'],"tts_fa":frasi[2]['tts_fa'],"voce":frasi[2]['voce']},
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
 'sir':'sazio','joonet':'la tua anima','joone':'anima di',
 'bah':'oh! (meraviglia)','ghormeh':'stufato','sabzi':'erbe',
 'nist':'non è','khub-e':'è buono / va bene',
})
d['seedVersion'] = 28
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
