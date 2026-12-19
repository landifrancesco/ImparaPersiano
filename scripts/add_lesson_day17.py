#!/usr/bin/env python3
import json, copy
p='data/seed.json'
d=json.load(open(p))
assert d['seedVersion']==11 and max(l['dayNumber'] for l in d['lessons'])==16
frasi=[
 {"finglish":"aval chaai khordim, ba'd raftim baazaar","italiano":"prima abbiamo bevuto il tè, poi siamo andati al bazaar","nota_it":"La sequenza di un racconto: aval (prima) … ba'd (poi). Khordim = abbiamo bevuto/mangiato, raftim = siamo andati.","tts_fa":"اول چایی خوردیم، بعد رفتیم بازار","voce":"maschile","registro":"informale","nota_registro":"Ba'd è il poi parlato; sepas è il poi per intero, da racconto curato o in ufficio. Anche be baazaar raftim è più completo.","variante":{"registro":"formale","finglish":"aval chaai khordim, sepas be baazaar raftim","tts_fa":"اول چایی خوردیم، سپس به بازار رفتیم","voce":"maschile"}},
 {"finglish":"daastaan ro ta'rif kon","italiano":"racconta la storia","nota_it":"Daastaan = storia/racconto, ta'rif kon = racconta (letteralmente «fai il racconto»). La frase per far partire una storia.","tts_fa":"داستان رو تعریف کن","voce":"femminile","registro":"informale","nota_registro":"Kon è il tu tra amici; con una persona anziana o un professore serve konid e raa al posto di ro.","variante":{"registro":"formale","finglish":"daastaan raa ta'rif konid","tts_fa":"داستان را تعریف کنید","voce":"femminile","italiano":"racconti la storia (Lei)"}},
 {"finglish":"to aval begu, man ba'd migam","italiano":"tu parla prima, io dico dopo","nota_it":"Begu = di'/parla, migam = dico. Utile per darsi i turni in una conversazione o in un racconto a due voci.","tts_fa":"تو اول بگو، من بعد می‌گم","voce":"femminile","registro":"informale","nota_registro":"Con to e begu dai del tu; befarmaaid è il «prego, dica» cortese per il Lei, e miguyam è dico per intero.","variante":{"registro":"formale","finglish":"shomaa aval befarmaaid, man ba'd miguyam","tts_fa":"شما اول بفرمایید، من بعد می‌گویم","voce":"femminile","italiano":"Lei parli prima, io dico dopo"}},
 {"finglish":"diruz ye daastaan-e qashang shenidam","italiano":"ieri ho sentito una bella storia","nota_it":"Shenidam = ho sentito/ascoltato. Ye = una, qashang = bella: ye daastaan-e qashang, una bella storia.","tts_fa":"دیروز یه داستان قشنگ شنیدم","voce":"maschile","registro":"informale","nota_registro":"Ye e qashang sono parlati; yek e zibaa sono per intero, più formali in un racconto scritto o curato.","variante":{"registro":"formale","finglish":"diruz yek daastaan-e zibaa shenidam","tts_fa":"دیروز یک داستان زیبا شنیدم","voce":"maschile"}},
 {"finglish":"aakhar hame khandidim","italiano":"alla fine abbiamo riso tutti","nota_it":"Aakhar = alla fine, il terzo passo del racconto dopo aval e ba'd. Khandidim = abbiamo riso, hame = tutti.","tts_fa":"آخر همه خندیدیم","voce":"femminile","registro":"informale","nota_registro":"Aakhar da solo è parlato; dar paayaan (alla fine, letteralmente «nella fine») è la forma per intero e formale.","variante":{"registro":"formale","finglish":"dar paayaan hame khandidim","tts_fa":"در پایان همه خندیدیم","voce":"femminile"}},
 {"finglish":"ba'dan baraat ta'rif mikonam","italiano":"te lo racconto dopo","nota_it":"Ba'dan = dopo/più tardi, baraat = per te, ta'rif mikonam = racconto. La promessa classica quando ora non c'è tempo.","tts_fa":"بعداً برات تعریف می‌کنم","voce":"maschile","registro":"informale","nota_registro":"Baraat è per te tra amici; baraaye shomaa è per Lei, con una persona più grande o sconosciuta.","variante":{"registro":"formale","finglish":"ba'dan baraaye shomaa ta'rif mikonam","tts_fa":"بعداً برای شما تعریف می‌کنم","voce":"maschile","italiano":"glielo racconto dopo (a Lei)"}},
]
def q(f,others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson={
 "date":"2026-12-31","dayNumber":17,"topic":"Raccontare: prima, poi, alla fine",
 "content":{
  "titolo_it":"Raccontare in ordine: aval, ba'd, aakhar",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"diruz chi shod? daastaan ro ta'rif kon!","italiano":"Ieri cosa è successo? Racconta la storia!","tts_fa":"دیروز چی شد؟ داستان رو تعریف کن!","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"aval chaai khordim, ba'd raftim baazaar.","italiano":"Prima abbiamo bevuto il tè, poi siamo andati al bazaar.","tts_fa":"اول چایی خوردیم، بعد رفتیم بازار.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"ba'd chi shod?","italiano":"E poi cosa è successo?","tts_fa":"بعد چی شد؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"unjaa ye daastaan-e qashang shenidam.","italiano":"Lì ho sentito una bella storia.","tts_fa":"اونجا یه داستان قشنگ شنیدم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"aakhar chi shod?","italiano":"Alla fine cosa è successo?","tts_fa":"آخر چی شد؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"aakhar hame khandidim! ba'dan baraat ta'rif mikonam.","italiano":"Alla fine abbiamo riso tutti! Te lo racconto dopo.","tts_fa":"آخر همه خندیدیم! بعداً برات تعریف می‌کنم.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"na, alaan ta'rif kon!","italiano":"No, raccontalo adesso!","tts_fa":"نه، الان تعریف کن!","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham vuole la giornata di ieri in ordine: inizia il racconto.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"diruz chi shod?","italiano":"Ieri cosa è successo?","tts_fa":"دیروز چی شد؟"},
    "opzioni":[
     {"finglish":"aval chaai khordim, ba'd raftim baazaar.","italiano":"Prima abbiamo bevuto il tè, poi siamo andati al bazaar.","nota_it":"Racconto in ordine: aval (prima) e ba'd (poi) guidano chi ascolta. Si può dire anche solo raftim baazaar, ma senza aval/ba'd la storia perde il filo.","tts_fa":"اول چایی خوردیم، بعد رفتیم بازار.","reazione":{"nome":"Elham","genere":"femminile","finglish":"ba'd chi shod?","italiano":"E poi cosa è successo?","tts_fa":"بعد چی شد؟"}},
     {"finglish":"raftim baazaar.","italiano":"Siamo andati al bazaar.","nota_it":"Corretto e naturale, ma è solo un pezzo: con aval… ba'd… racconti la sequenza intera e Elham segue meglio.","tts_fa":"رفتیم بازار.","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"aval chi shod?","italiano":"Prima cosa è successo?","tts_fa":"اول چی شد؟"}},
     {"finglish":"aakhar hame khandidim.","italiano":"Alla fine abbiamo riso tutti.","nota_it":"Aakhar è la fine del racconto: se parti da lì, Elham non capisce perché ridete. Prima aval, poi ba'd, alla fine aakhar.","tts_fa":"آخر همه خندیدیم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"aval begu!","italiano":"Di' prima l'inizio!","tts_fa":"اول بگو!"}},
    ]},
   {"situazione_it":"La madre di Elham ama le storie: chiedile di raccontare, con il Lei.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"maadaram daastaan kheyli dust daare.","italiano":"Mia madre ama molto le storie.","tts_fa":"مادرم داستان خیلی دوست داره."},
    "opzioni":[
     {"finglish":"daastaan raa ta'rif konid.","italiano":"Racconti la storia (Lei).","nota_it":"Con una persona anziana: raa invece di ro e konid invece di kon. Stesso significato, registro giusto.","tts_fa":"داستان را تعریف کنید.","reazione":{"nome":"Elham","genere":"femminile","finglish":"maadaram khoshhaal mishe!","italiano":"Mia madre sarà contenta!","tts_fa":"مادرم خوشحال می‌شه!"}},
     {"finglish":"ba'd chi shod?","italiano":"E poi cosa è successo?","nota_it":"Domanda naturale per far continuare un racconto già iniziato; per chiedere di iniziare con il Lei serve daastaan raa ta'rif konid.","tts_fa":"بعد چی شد؟","accettabile":True,"reazione":{"nome":"Elham","genere":"femminile","finglish":"aval daastaan ro begu!","italiano":"Prima di' la storia!","tts_fa":"اول داستان رو بگو!"}},
     {"finglish":"daastaan ro ta'rif kon.","italiano":"Racconta la storia (tu).","nota_it":"Il significato è giusto, ma kon è il tu tra amici: con la madre di Elham ci vuole il Lei, konid.","tts_fa":"داستان رو تعریف کن.","reazione":{"nome":"Elham","genere":"femminile","finglish":"baa maadaram konid begu!","italiano":"Con mia madre di' konid!","tts_fa":"با مادرم کنید بگو!"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Il racconto in tre passi: aval (prima) … ba'd (poi) … aakhar (alla fine). Per far partire una storia: daastaan ro ta'rif kon! E per farla continuare: ba'd chi shod? (e poi cosa è successo?)."},
  "cultura":{"titolo_it":"Daastaan: le storie che tengono insieme",
   "testo_it":"In Persia il racconto è un'arte antica: lo Shahnameh di Ferdowsi racconta in versi la storia dei re, e a casa le nonne raccontano le qesse, le fiabe, con i bambini intorno al sofreh e un bicchiere di chaai in mano. Chi ascolta partecipa: chiede «ba'd chi shod?» (e poi?) e alla fine tutti ridono o sospirano insieme. Dire «ye daastaan-e qashang shenidam» (ho sentito una bella storia) è il modo più semplice per entrare in questa tradizione.",
   "espressione":{"finglish":"ye daastaan-e qashang","italiano":"una bella storia","nota_it":"Ye + daastaan-e + qashang: una bella storia. Qashang è la parola parlata per bello, la stessa dei confronti di ieri.","tts_fa":"یه داستان قشنگ"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"aval chaai khordim ba'd raftim baazaar","opzioni":["aval","chaai","khordim","ba'd","raftim","baazaar"],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «te lo racconto dopo»","risposta":frasi[5]['finglish'],"opzioni":[],"spiegazione_it":frasi[5]['nota_it'],"tts_fa":frasi[5]['tts_fa'],"voce":frasi[5]['voce']},
    {"tipo":"listen_type","consegna_it":"Ascolta e scrivi","risposta":frasi[3]['finglish'],"opzioni":[],"spiegazione_it":frasi[3]['italiano']+". "+frasi[3]['nota_it'],"tts_fa":frasi[3]['tts_fa'],"voce":frasi[3]['voce']},
    {"tipo":"speak","consegna_it":"Dillo ad alta voce","risposta":frasi[4]['finglish'],"opzioni":[],"spiegazione_it":frasi[4]['italiano'],"tts_fa":frasi[4]['tts_fa'],"voce":frasi[4]['voce']},
   ],
  },
 },
}
d['lessons'].append(lesson)
for f in frasi:
    card=copy.deepcopy(f); card.update({"topic":lesson['topic'],"box":0,"dueDate":lesson['date'],"due":False,"seen":0,"correct":0,"wrong":0,"reps":0,"saved":False,"lastSeenDate":""})
    d['phrases'].append(card)
d['seedVersion']=12
json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)
print('ok lessons',len(d['lessons']),'phrases',len(d['phrases']),'seedVersion',d['seedVersion'])
