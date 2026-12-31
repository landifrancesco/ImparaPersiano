#!/usr/bin/env python3
"""Giorno 29 (2027-01-12): a casa di Elham, khosh aamadi e ospitalita',
aggiunta nella run di giovedi' 2026-12-31 in coda al percorso, senza
spostare date/dayNumber esistenti (progressi intoccabili). Apre
l'Unita' 5 (giorni 29-35, Casa e ospitalita')."""
import json, copy, gzip, base64
p = 'data/seed.json'
d = json.load(open(p))
assert d['seedVersion'] == 26 and max(l['dayNumber'] for l in d['lessons']) == 28
frasi = [
 {"finglish":"khosh aamadi!","italiano":"benvenuto!","nota_it":"Khosh vuol dire piacevole e aamadi, sei venuto, mette la gioia dell'arrivo in due parole: chi apre la porta dice che la tua presenza è una cosa bella, prima ancora di farti sedere.","tts_fa":"خوش آمدی!","voce":"femminile","registro":"informale","nota_registro":"Aamadi dà del tu a chi conosci bene; aamadid accoglie con il Lei, come si fa con un ospite più grande o appena conosciuto.","variante":{"registro":"formale","finglish":"khosh aamadid!","tts_fa":"خوش آمدید!","voce":"femminile","italiano":"benvenuto! (Lei)"}},
 {"finglish":"beshin, raahat baash.","italiano":"siediti, mettiti comodo.","nota_it":"Beshin fa sedere e raahat, comodo, toglie la formalità di dosso: baash, stai, chiede di stare senza pensieri, perché in casa persiana l'ospite non deve sentirsi in visita.","tts_fa":"بشین، راحت باش.","voce":"femminile","registro":"informale","nota_registro":"Beshin e baash danno del tu; beshinid e baashid dicono la stessa accoglienza con il Lei, senza perdere calore.","variante":{"registro":"formale","finglish":"beshinid, raahat baashid.","tts_fa":"بشینید، راحت باشید.","voce":"femminile","italiano":"si sieda, si metta comodo. (Lei)"}},
 {"finglish":"chaay mikhori yaa ghahve?","italiano":"vuoi un tè o un caffè?","nota_it":"Mikhori, bevi, è il verbo anche per il tè, che in persiano si beve come si mangia: yaa mette le due scelte una accanto all'altra e lascia all'ospite l'ultima parola.","tts_fa":"چای می‌خوری یا قهوه؟","voce":"femminile","registro":"informale","nota_registro":"Mikhori chiede a chi ti è vicino; mikhorid chiede con il Lei, come si offre da bere a un ospite rispettato.","variante":{"registro":"formale","finglish":"chaay mikhorid yaa ghahve?","tts_fa":"چای می‌خورید یا قهوه؟","voce":"femminile","italiano":"vuole un tè o un caffè? (Lei)"}},
 {"finglish":"dastet dard nakone.","italiano":"grazie di cuore.","nota_it":"Dastet è la tua mano e dard nakone, che non faccia male: si ringrazia augurando salute alla mano che ha preparato, portato, versato, perché il grazie persiano guarda il gesto, non solo il regalo.","tts_fa":"دستت درد نکنه.","voce":"maschile","registro":"informale","nota_registro":"Dastet è la tua mano con il tu; dast-e shomaa dice la stessa gratitudine con il Lei, a chi ti ha ospitato con rispetto.","variante":{"registro":"formale","finglish":"dast-e shomaa dard nakone.","tts_fa":"دست شما درد نکنه.","voce":"maschile","italiano":"grazie di cuore. (Lei)"}},
 {"finglish":"khune khune-ye khodete.","italiano":"fai come a casa tua.","nota_it":"Khune ripetuta due volte fa il giro completo: questa casa, khune-ye khodete, è casa tua stessa, con -ete che attacca il tuo alla fine e cancella la distanza tra ospite e padrone di casa.","tts_fa":"خونه خونه‌ی خودته.","voce":"femminile","registro":"informale","nota_registro":"Khodete è tuo con il tu attaccato in fondo; khodetun-e allarga il tuo al Lei di cortesia, come si dice a un ospite onorato.","variante":{"registro":"formale","finglish":"khune khune-ye khodetun-e.","tts_fa":"خونه خونه‌ی خودتونه.","voce":"femminile","italiano":"faccia come a casa sua. (Lei)"}},
 {"finglish":"emshab haminja bemun.","italiano":"resta qui stasera.","nota_it":"Emshab è questa notte e haminja, proprio qui, inchioda il posto: bemun, resta, è l'invito che allunga la serata, perché in Iran la visita bella non finisce mai in fretta.","tts_fa":"امشب همینجا بمون.","voce":"femminile","registro":"informale","nota_registro":"Bemun invita chi ti è vicino con il tu; bemunid invita con il Lei, con la stessa insistenza gentile di chi non vuole lasciarti andare.","variante":{"registro":"formale","finglish":"emshab haminja bemunid.","tts_fa":"امشب همینجا بمونید.","voce":"femminile","italiano":"resti qui stasera. (Lei)"}},
]
def q(f, others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson = {
 "date":"2027-01-12","dayNumber":29,"topic":"A casa di Elham: khosh aamadi, chaay mikhori?",
 "unitTitle":"Casa e ospitalità",
 "content":{
  "titolo_it":"Francesco arriva a casa di Elham: tè, taarof e una serata lunga",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"khosh aamadi, Francesco! befarmaiid tu.","italiano":"Benvenuto, Francesco! Entra pure.","tts_fa":"خوش آمدی، فرانچسکو! بفرمایید تو.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"mersi, Elham. khune-at kheyli ghashang-e.","italiano":"Grazie, Elham. Casa tua è molto bella.","tts_fa":"مرسی، الهام. خونه‌ات خیلی قشنگه.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"beshin, raahat baash. khune khune-ye khodete.","italiano":"Siediti, mettiti comodo. Fai come a casa tua.","tts_fa":"بشین، راحت باش. خونه خونه‌ی خودته.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"kheyli mamnunam.","italiano":"Grazie mille.","tts_fa":"خیلی ممنونم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"chaay mikhori yaa ghahve?","italiano":"Vuoi un tè o un caffè?","tts_fa":"چای می‌خوری یا قهوه؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"chaay mikhoram, lotfan.","italiano":"Prendo un tè, per favore.","tts_fa":"چای می‌خورم، لطفاً.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"befarmaiid, chaay haazer-e.","italiano":"Ecco a te, il tè è pronto.","tts_fa":"بفرمایید، چای حاضره.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"dastet dard nakone, chaay kheyli khub-e.","italiano":"Grazie di cuore, il tè è molto buono.","tts_fa":"دستت درد نکنه، چای خیلی خوبه.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"emshab haminja bemun, shaam mikhorim.","italiano":"Resta qui stasera, ceniamo insieme.","tts_fa":"امشب همینجا بمون، شام می‌خوریم.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"baashe, mimunam. dastet dard nakone.","italiano":"Va bene, resto. Grazie di cuore.","tts_fa":"باشه، می‌مونم. دستت درد نکنه.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham interpreta una padrona di casa più grande che ti accoglie con il Lei: rispondi con il Lei e ringraziala per il tè.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"khosh aamadid, befarmaiid chaay bokhorid.","italiano":"Benvenuto, prego, prenda un tè. (Lei)","tts_fa":"خوش آمدید، بفرمایید چای بخورید."},
    "opzioni":[
     {"finglish":"dast-e shomaa dard nakone, chaay mikhoram.","italiano":"Grazie di cuore, prendo il tè. (Lei)","nota_it":"Dast-e shomaa ringrazia con il Lei la mano che ha versato il tè: è il grazie più caldo che un ospite possa lasciare a chi lo accoglie.","tts_fa":"دست شما درد نکنه، چای می‌خورم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"khosh aamadid, raahat baashid.","italiano":"Benvenuto, si metta comodo. (Lei)","tts_fa":"خوش آمدید، راحت باشید."}},
     {"finglish":"kheyli mamnunam, chaay mikhoram.","italiano":"Grazie mille, prendo il tè.","nota_it":"Kheyli mamnunam, grazie mille, è cortese e naturale: dast-e shomaa dard nakone aggiunge il grazie alla mano che ha preparato, che in casa persiana vale doppio.","tts_fa":"خیلی ممنونم، چای می‌خورم.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"befarmaiid, beshinid.","italiano":"Prego, si sieda. (Lei)","tts_fa":"بفرمایید، بشینید."}},
     {"finglish":"dastet dard nakone, beshin!","italiano":"Grazie, siediti!","nota_it":"Dastet e beshin danno del tu a chi ti sta accogliendo con il Lei: l'ospite ringrazia con dast-e shomaa e lascia sedere chi è in casa sua.","tts_fa":"دستت درد نکنه، بشین!","reazione":{"nome":"Elham","genere":"femminile","finglish":"befarmaiid, chaay haazer ast.","italiano":"Prego, il tè è pronto. (Lei)","tts_fa":"بفرمایید، چای حاضر است."}},
    ]},
   {"situazione_it":"Elham ti invita a restare a cena e dice che la casa è anche tua: accetta con calore e ringraziala.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"emshab haminja bemun, khune khune-ye khodete.","italiano":"Resta qui stasera, fai come a casa tua.","tts_fa":"امشب همینجا بمون، خونه خونه‌ی خودته."},
    "opzioni":[
     {"finglish":"baashe, mimunam. dastet dard nakone.","italiano":"Va bene, resto. Grazie di cuore.","nota_it":"Baashe accetta senza farsi pregare troppo e dastet dard nakone ringrazia la mano che cucinerà: è così che un invito a cena si chiude in bellezza.","tts_fa":"باشه، می‌مونم. دستت درد نکنه.","reazione":{"nome":"Elham","genere":"femminile","finglish":"kheyli khub-e, shaam mikhorim.","italiano":"Benissimo, ceniamo insieme.","tts_fa":"خیلی خوبه، شام می‌خوریم."}},
     {"finglish":"kheyli mamnunam, mimunam.","italiano":"Grazie mille, resto.","nota_it":"Kheyli mamnunam e mimunam accettano con gratitudine chiara: dastet dard nakone aggiunge il grazie speciale per chi cucina e ospita.","tts_fa":"خیلی ممنونم، می‌مونم.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"raahat baash, chaay mikhori?","italiano":"Mettiti comodo, vuoi un tè?","tts_fa":"راحت باش، چای می‌خوری؟"}},
     {"finglish":"na, emshab miram va tanhaa mikhoram.","italiano":"No, stasera vado e mangio da solo.","nota_it":"Miram e tanhaa mikhoram chiudono la porta all'invito appena ricevuto: dopo khune khune-ye khodete, rifiutare così suona come rifiutare la casa stessa.","tts_fa":"نه، امشب می‌رم و تنها می‌خورم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"bemun, lotfan, shaam haazer-e.","italiano":"Resta, per favore, la cena è pronta.","tts_fa":"بمون، لطفاً، شام حاضره."}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Accogliere e farsi accogliere, passo passo: khosh aamadi per dare il benvenuto, beshin raahat baash per far sedere comodo, chaay mikhori yaa ghahve per offrire da bere, dastet dard nakone per ringraziare chi ha preparato, khune khune-ye khodete per dire fai come a casa tua, emshab haminja bemun per invitare a restare. Con il Lei: aamadid, beshinid e baashid, mikhorid, dast-e shomaa, khodetun-e, bemunid."},
  "cultura":{"titolo_it":"Il taarof a casa: l'ospite è una benedizione",
   "testo_it":"In una casa persiana l'ospite, mehmoon, porta fortuna: gli si offre il posto migliore, il tè arriva senza che lo chieda e l'invito a restare a cena si ripete con insistenza gentile, è il taarof. Khune khune-ye khodete, fai come a casa tua, non è una formula vuota: significa che per quella sera la casa ha un padrone in più, e dastet dard nakone è il grazie che chiude il cerchio, rivolto alla mano che ha versato e cucinato.",
   "espressione":{"finglish":"khune khune-ye khodete","italiano":"fai come a casa tua","nota_it":"Khune detta due volte sposta la proprietà con le parole: khodete, tuo, attaccato in fondo, fa dell'ospite uno di casa per tutta la serata.","tts_fa":"خونه خونه‌ی خودته"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"khune khune-ye khodete","opzioni":["khune","khune-ye","khodete"],"spiegazione_it":frasi[4]['nota_it'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «grazie di cuore.»","risposta":frasi[3]['finglish'],"opzioni":[],"spiegazione_it":frasi[3]['nota_it'],"tts_fa":frasi[3]['tts_fa'],"voce":frasi[3]['voce']},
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
 'aamadi':'sei venuto / sei arrivato','chaay':'tè','khodet-e':'è tuo',
 'khodete':'tuo','khodetun-e':'è suo (Lei)','haminja':'proprio qui',
 'bemun':'resta','bemunid':'resti (Lei)','befarmaiid':'prego / entri pure',
 'khune-at':'casa tua','ghashang-e':'è bella','haazer-e':'è pronto',
 'mimunam':'resto','mehmoon':'ospite','shaam':'cena',
 'dast-e':'mano di','beshinid':'si sieda (Lei)',
})
d['seedVersion'] = 27
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
pack = {'gz': base64.b64encode(
    gzip.compress(json.dumps(d, ensure_ascii=False).encode('utf-8'))).decode()}
open('data/seed.pack.json', 'w').write(json.dumps(pack))
print('ok lessons', len(d['lessons']), 'phrases', len(d['phrases']),
      'seedVersion', d['seedVersion'], 'gloss', len(d['gloss']))
