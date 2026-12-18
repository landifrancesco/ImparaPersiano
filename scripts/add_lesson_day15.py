#!/usr/bin/env python3
"""Add day 15 lesson (2026-12-29) to data/seed.json. Idempotent guard."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "data/seed.json")
seed = json.load(open(path, encoding="utf-8"))
if any(l["dayNumber"] == 15 for l in seed["lessons"]):
    raise SystemExit("day 15 already present")

frasi = [
  {"finglish":"be nazaram, in khube","italiano":"secondo me, questo va bene / è bello",
   "nota_it":"be nazaram = secondo me (nazar = opinione, -am = mia). Apre un'opinione senza imporla.",
   "tts_fa":"به نظرم، این خوبه","voce":"femminile","registro":"informale",
   "nota_registro":"Khube è la forma parlata di ogni giorno; khub ast è per intero, più formale con sconosciuti, professori o persone più grandi.",
   "variante":{"registro":"formale","finglish":"be nazar-e man, in khub ast","tts_fa":"به نظر من، این خوب است","voce":"femminile"}},
  {"finglish":"fekr mikonam ke doroste","italiano":"penso che sia giusto",
   "nota_it":"fekr mikonam = penso; ke = che; doroste = è giusto/corretto. La struttura per dire cosa credi.",
   "tts_fa":"فکر می‌کنم که درسته","voce":"maschile","registro":"informale",
   "nota_registro":"Doroste è parlato; dorost ast è per intero e suona più formale, per esempio in ufficio o con un professore.",
   "variante":{"registro":"formale","finglish":"fekr mikonam ke dorost ast","tts_fa":"فکر می‌کنم که درست است","voce":"maschile"}},
  {"finglish":"to chi fekr mikoni?","italiano":"tu cosa pensi?",
   "nota_it":"La domanda che rilancia: to = tu, chi = cosa, fekr mikoni = pensi.",
   "tts_fa":"تو چی فکر می‌کنی؟","voce":"femminile","registro":"informale",
   "nota_registro":"Con to e mikoni dai del tu a un amico; con shomaa e mikonid dai del Lei: professore, anziani, sconosciuti.",
   "variante":{"registro":"formale","finglish":"shomaa chi fekr mikonid?","tts_fa":"شما چی فکر می‌کنید؟","voce":"femminile"}},
  {"finglish":"movaafegham","italiano":"sono d'accordo",
   "nota_it":"Una parola sola: movaafegh = d'accordo, -am = io sono.",
   "tts_fa":"موافقم","voce":"maschile","registro":"informale",
   "nota_registro":"Movaafegham è il parlato quotidiano; movaafegh hastam è per intero, più rispettoso con chi non conosci bene.",
   "variante":{"registro":"formale","finglish":"movaafegh hastam","tts_fa":"موافق هستم","voce":"maschile"}},
  {"finglish":"movaafegh nistam, vali mifahmam","italiano":"non sono d'accordo, ma capisco",
   "nota_it":"Il modo gentile di dissentire: prima il no, poi vali (ma) + mifahmam (capisco).",
   "tts_fa":"موافق نیستم، ولی می‌فهمم","voce":"femminile","registro":"informale",
   "nota_registro":"Vali è il «ma» parlato di ogni giorno; ammaa è per intero e più formale, da riunione o discorso curato.",
   "variante":{"registro":"formale","finglish":"movaafegh nistam, ammaa mifahmam","tts_fa":"موافق نیستم، اما می‌فهمم","voce":"femminile"}},
  {"finglish":"shaayad hagh baa to baashe","italiano":"forse hai ragione tu",
   "nota_it":"shaayad = forse; hagh baa to = la ragione è con te; baashe = sia. Concedere con eleganza.",
   "tts_fa":"شاید حق با تو باشه","voce":"maschile","registro":"informale",
   "nota_registro":"Con to e baashe parli a un amico; con shomaa e baashad dai del Lei, per esempio a una persona più grande.",
   "variante":{"registro":"formale","finglish":"shaayad hagh baa shomaa baashad","tts_fa":"شاید حق با شما باشد","voce":"maschile"}},
]

def choice(consegna, risposta, opzioni, spiegazione, tts, voce):
    return {"tipo":"choice","consegna_it":consegna,"risposta":risposta,"opzioni":opzioni,
            "spiegazione_it":spiegazione,"tts_fa":tts,"voce":voce}

mattina, pomeriggio = [], []
for i, f in enumerate(frasi):
    others = [x["italiano"] for x in frasi if x is not f][:3]
    others_f = [x["finglish"] for x in frasi if x is not f][:3]
    slot = mattina if i < 3 else pomeriggio
    slot.append(choice(f"Cosa significa «{f['finglish']}»?", f["italiano"],
                       [f["italiano"]] + others, f["nota_it"], f["tts_fa"], f["voce"]))
    slot.append(choice(f"Come si dice «{f['italiano']}»?", f["finglish"],
                       [f["finglish"]] + others_f, f["nota_it"], f["tts_fa"], f["voce"]))

lesson = {
 "date":"2026-12-29","dayNumber":15,"topic":"Opinioni: secondo me","unitTitle":"Opinioni e racconti",
 "content":{
  "titolo_it":"Secondo me: dire la tua opinione",
  "dialogo":[
    {"nome":"Elham","genere":"femminile","finglish":"emshab in film ro bebinim?","italiano":"Stasera guardiamo questo film?","tts_fa":"امشب این فیلم رو ببینیم؟","registro":"informale"},
    {"nome":"Francesco","genere":"maschile","finglish":"be nazaram, in khube. to chi fekr mikoni?","italiano":"Secondo me è bello. Tu cosa pensi?","tts_fa":"به نظرم، این خوبه. تو چی فکر می‌کنی؟","registro":"informale"},
    {"nome":"Elham","genere":"femminile","finglish":"fekr mikonam ke doroste, vali kami tulani-e.","italiano":"Penso che sia giusto, ma è un po' lungo.","tts_fa":"فکر می‌کنم که درسته، ولی کمی طولانیه.","registro":"informale"},
    {"nome":"Francesco","genere":"maschile","finglish":"movaafegham. aval chaai bokhorim?","italiano":"Sono d'accordo. Prima beviamo un tè?","tts_fa":"موافقم. اول چایی بخوریم؟","registro":"informale"},
    {"nome":"Elham","genere":"femminile","finglish":"movaafegh nistam, vali mifahmam: khaste-i.","italiano":"Non sono d'accordo, ma capisco: sei stanco.","tts_fa":"موافق نیستم، ولی می‌فهمم: خسته‌ای.","registro":"informale"},
    {"nome":"Francesco","genere":"maschile","finglish":"shaayad hagh baa to baashe. film-e kutaah bebinim!","italiano":"Forse hai ragione tu. Guardiamo un film corto!","tts_fa":"شاید حق با تو باشه. فیلم کوتاه ببینیم!","registro":"informale"},
    {"nome":"Elham","genere":"femminile","finglish":"aali-e! be nazaram, in behtare.","italiano":"Perfetto! Secondo me questo è meglio.","tts_fa":"عالیه! به نظرم، این بهتره.","registro":"informale"},
  ],
  "scelte":[
    {"situazione_it":"Elham propone un film: di' la tua opinione e chiedi la sua.",
     "battuta":{"nome":"Elham","genere":"femminile","finglish":"emshab in film ro bebinim?","italiano":"Stasera guardiamo questo film?","tts_fa":"امشب این فیلم رو ببینیم؟"},
     "opzioni":[
       {"finglish":"be nazaram, in khube. to chi fekr mikoni?","italiano":"Secondo me è bello. Tu cosa pensi?","nota_it":"La mossa completa: opinione tua (be nazaram) + domanda a lei (to chi fekr mikoni?). Una conversazione, non un monologo.","tts_fa":"به نظرم، این خوبه. تو چی فکر می‌کنی؟",
        "reazione":{"nome":"Elham","genere":"femminile","finglish":"manam movaafegham!","italiano":"Anch'io sono d'accordo!","tts_fa":"منم موافقم!"}},
       {"finglish":"khube.","italiano":"Va bene.","nota_it":"Corretto ma chiuso: khube da solo non dice perché né chiede l'opinione di Elham. Aggiungi be nazaram e la domanda.","tts_fa":"خوبه.",
        "reazione":{"nome":"Elham","genere":"femminile","finglish":"khub, pas bebinim.","italiano":"Bene, allora guardiamolo.","tts_fa":"خوب، پس ببینیم."}},
       {"finglish":"nemikhaam.","italiano":"Non voglio.","nota_it":"Rifiuto secco senza opinione né motivo: se non ti va, movaafegh nistam, vali mifahmam dissente con gentilezza.","tts_fa":"نمی‌خوام.",
        "reazione":{"nome":"Elham","genere":"femminile","finglish":"cheraa? nazaret chie?","italiano":"Perché? Qual è la tua opinione?","tts_fa":"چرا؟ نظرت چیه؟"}},
     ]},
    {"situazione_it":"Non sei d'accordo con Elham, ma vuoi restare gentile.",
     "battuta":{"nome":"Elham","genere":"femminile","finglish":"fekr mikonam ke in film behtare.","italiano":"Penso che questo film sia meglio.","tts_fa":"فکر می‌کنم که این فیلم بهتره."},
     "opzioni":[
       {"finglish":"movaafegh nistam, vali mifahmam.","italiano":"Non sono d'accordo, ma capisco.","nota_it":"Dissentire alla persiana: il no è chiaro, ma vali mifahmam mostra che hai ascoltato. Si può dire anche movaafegham se invece sei d'accordo.","tts_fa":"موافق نیستم، ولی می‌فهمم.",
        "reazione":{"nome":"Elham","genere":"femminile","finglish":"shaayad hagh baa to baashe.","italiano":"Forse hai ragione tu.","tts_fa":"شاید حق با تو باشه."}},
       {"finglish":"na, dorost nist!","italiano":"No, non è giusto!","nota_it":"Troppo secco: dorost nist colpisce l'opinione dell'altra persona. Il vali (ma) ammorbidisce tutto.","tts_fa":"نه، درست نیست!",
        "reazione":{"nome":"Elham","genere":"femminile","finglish":"baashe... aaraam baash.","italiano":"Va bene... stai tranquillo.","tts_fa":"باشه... آرام باش."}},
       {"finglish":"movaafegham.","italiano":"Sono d'accordo.","nota_it":"Questa dice il contrario di ciò che pensi: movaafegham = sono d'accordo. Per dissentire serve movaafegh nistam.","tts_fa":"موافقم.",
        "reazione":{"nome":"Elham","genere":"femminile","finglish":"aali-e, pas in ro bebinim!","italiano":"Perfetto, allora guardiamo questo!","tts_fa":"عالیه، پس این رو ببینیم!"}},
     ]},
  ],
  "frasi": frasi,
  "pattern":{"testo_it":"Opinione in tre mosse: be nazaram (secondo me) + fekr mikonam ke… (penso che…) + to chi fekr mikoni? (tu cosa pensi?). D'accordo: movaafegham; non d'accordo ma gentile: movaafegh nistam, vali mifahmam."},
  "cultura":{"titolo_it":"Opinioni davanti a un chaai",
   "testo_it":"In Persia le opinioni si scambiano con calma, spesso davanti a un bicchiere di chaai: si ascolta, si concede qualcosa («shaayad hagh baa to baashe», forse hai ragione tu) e solo poi si dice la propria. È lo spirito del taarof, la cortesia persiana: dissentire va benissimo, ma con garbo. E quando la discussione si fa bella, qualcuno cita un verso di Hafez e tutti ridono: la poesia chiude ciò che la logica non chiude.",
   "espressione":{"finglish":"nazaret chie?","italiano":"qual è la tua opinione?","nota_it":"La domanda breve per chiedere a un amico cosa ne pensa: nazar = opinione, -et = tua.","tts_fa":"نظرت چیه؟"}},
  "quiz":{"mattina":mattina,"pomeriggio":pomeriggio,"sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"be nazaram, in khube","opzioni":["be","nazaram,","in","khube"],"spiegazione_it":frasi[0]["nota_it"],"tts_fa":frasi[0]["tts_fa"],"voce":frasi[0]["voce"]},
    {"tipo":"type","consegna_it":"Traduci: «tu cosa pensi?»","risposta":"to chi fekr mikoni?","opzioni":[],"spiegazione_it":frasi[2]["nota_it"],"tts_fa":frasi[2]["tts_fa"],"voce":frasi[2]["voce"]},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":"movaafegh nistam, vali mifahmam","opzioni":[],"spiegazione_it":"non sono d'accordo, ma capisco. "+frasi[4]["nota_it"],"tts_fa":frasi[4]["tts_fa"],"voce":frasi[4]["voce"]},
    {"tipo":"speak","consegna_it":"Dillo ad alta voce","risposta":"shaayad hagh baa to baashe","opzioni":[],"spiegazione_it":"forse hai ragione tu","tts_fa":frasi[5]["tts_fa"],"voce":frasi[5]["voce"]},
  ]},
 },
}

seed["lessons"].insert(0, lesson)
for f in frasi:
    if any(p["finglish"] == f["finglish"] for p in seed["phrases"]):
        continue
    card = {k: f[k] for k in ("finglish","italiano","nota_it","tts_fa","voce","registro","nota_registro","variante")}
    card.update({"topic": lesson["topic"], "box":0, "dueDate":"2026-12-29", "due":False,
                 "seen":0, "correct":0, "wrong":0, "reps":0, "saved":False, "lastSeenDate":""})
    seed["phrases"].append(card)
seed["seedVersion"] = int(seed["seedVersion"]) + 1
seed["exportedAt"] = "2026-12-17"
json.dump(seed, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"lessons={len(seed['lessons'])} phrases={len(seed['phrases'])} seedVersion={seed['seedVersion']}")
