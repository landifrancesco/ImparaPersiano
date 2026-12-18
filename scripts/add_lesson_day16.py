#!/usr/bin/env python3
import json, copy
p='data/seed.json'
d=json.load(open(p))
assert d['seedVersion']==7 and max(l['dayNumber'] for l in d['lessons'])==15
frasi=[
 {"finglish":"in az un behtare","italiano":"questo è meglio di quello","nota_it":"behtar = meglio/più buono (khub → behtar). az = di, per confrontare: in az un = questo rispetto a quello.","tts_fa":"این از اون بهتره","voce":"femminile","registro":"informale","nota_registro":"Un e behtare sono parlati; aan e behtar ast sono per intero, più formali con sconosciuti o in ufficio.","variante":{"registro":"formale","finglish":"in az aan behtar ast","tts_fa":"این از آن بهتر است","voce":"femminile"}},
 {"finglish":"in khune bozorgtar-e","italiano":"questa casa è più grande","nota_it":"bozorg = grande, -tar = più: bozorgtar = più grande. Il comparativo si fa attaccando -tar all'aggettivo.","tts_fa":"این خونه بزرگ‌تره","voce":"maschile","registro":"informale","nota_registro":"Khune è la casa parlata; khaane è per intero e formale. Anche -e finale diventa ast.","variante":{"registro":"formale","finglish":"in khaane bozorgtar ast","tts_fa":"این خانه بزرگ‌تر است","voce":"maschile"}},
 {"finglish":"to az man javuntar-i?","italiano":"tu sei più giovane di me?","nota_it":"javun = giovane, javuntar = più giovane. az man = di me. -i finale = tu sei.","tts_fa":"تو از من جوون‌تری؟","voce":"femminile","registro":"informale","nota_registro":"Con to e -i dai del tu a un amico; con shomaa e -id dai del Lei a una persona più grande o sconosciuta.","variante":{"registro":"formale","finglish":"shomaa az man javaantar hastid?","tts_fa":"شما از من جوان‌تر هستید؟","voce":"femminile"}},
 {"finglish":"in arzuntar-e, vali un qashangtar-e","italiano":"questo è più economico, ma quello è più bello","nota_it":"arzun = economico, qashang = bello. Due confronti in una frase, legati da vali (ma).","tts_fa":"این ارزون‌تره، ولی اون قشنگ‌تره","voce":"maschile","registro":"informale","nota_registro":"Arzun, un e vali sono parlati; arzaan, aan e ammaa sono per intero, da discorso curato.","variante":{"registro":"formale","finglish":"in arzaantar ast, ammaa aan qashangtar ast","tts_fa":"این ارزان‌تر است، اما آن قشنگ‌تر است","voce":"maschile"}},
 {"finglish":"be nazaram, in behtarin-e","italiano":"secondo me, questo è il migliore","nota_it":"-tarin = il più: behtarin = il migliore. Riprendi be nazaram di ieri per dare il verdetto finale.","tts_fa":"به نظرم، این بهترینه","voce":"femminile","registro":"informale","nota_registro":"Behtarin-e è parlato; behtarin ast è per intero, più formale con un professore o in riunione.","variante":{"registro":"formale","finglish":"be nazar-e man, in behtarin ast","tts_fa":"به نظر من، این بهترین است","voce":"femminile"}},
 {"finglish":"kodum ro bishtar dust daari?","italiano":"quale ti piace di più?","nota_it":"kodum = quale, bishtar = di più, dust daari = ti piace/ami. La domanda per far scegliere.","tts_fa":"کدوم رو بیشتر دوست داری؟","voce":"maschile","registro":"informale","nota_registro":"Kodum ro e daari sono da tu tra amici; kodaam raa e daarid sono da Lei, per esempio con una persona anziana.","variante":{"registro":"formale","finglish":"kodaam raa bishtar dust daarid?","tts_fa":"کدام را بیشتر دوست دارید؟","voce":"maschile"}},
]
def q(f,others):
    return [
     {"tipo":"choice","consegna_it":f"Cosa significa «{f['finglish']}»?","risposta":f['italiano'],"opzioni":[f['italiano']]+[o['italiano'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
     {"tipo":"choice","consegna_it":f"Come si dice «{f['italiano']}»?","risposta":f['finglish'],"opzioni":[f['finglish']]+[o['finglish'] for o in others],"spiegazione_it":f['nota_it'],"tts_fa":f['tts_fa'],"voce":f['voce']},
    ]
lesson={
 "date":"2026-12-30","dayNumber":16,"topic":"Confronti: più e meno",
 "content":{
  "titolo_it":"Confrontare: più grande, migliore, il migliore",
  "dialogo":[
   {"nome":"Elham","genere":"femminile","finglish":"in do taa chaai: kodum ro bishtar dust daari?","italiano":"Questi due tè: quale ti piace di più?","tts_fa":"این دو تا چایی: کدوم رو بیشتر دوست داری؟","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"be nazaram, in az un behtare.","italiano":"Secondo me, questo è meglio di quello.","tts_fa":"به نظرم، این از اون بهتره.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"vali in arzuntar-e, un qashangtar-e!","italiano":"Ma questo è più economico, quello è più bello!","tts_fa":"ولی این ارزون‌تره، اون قشنگ‌تره!","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"in khune bozorgtar-e, pas inja chaai behtare.","italiano":"Questa casa è più grande, quindi qui il tè è meglio.","tts_fa":"این خونه بزرگ‌تره، پس اینجا چایی بهتره.","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"to az man javuntar-i, vali hagh baa to-e.","italiano":"Tu sei più giovane di me, ma hai ragione tu.","tts_fa":"تو از من جوون‌تری، ولی حق با توئه.","registro":"informale"},
   {"nome":"Francesco","genere":"maschile","finglish":"pas in behtarin-e: chaai baa to!","italiano":"Allora questo è il migliore: il tè con te!","tts_fa":"پس این بهترینه: چایی با تو!","registro":"informale"},
   {"nome":"Elham","genere":"femminile","finglish":"movaafegham! in behtarin chaai-e.","italiano":"Sono d'accordo! Questo è il tè migliore.","tts_fa":"موافقم! این بهترین چاییه.","registro":"informale"},
  ],
  "scelte":[
   {"situazione_it":"Elham ti mostra due tè e chiede quale preferisci: confrontali.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"kodum ro bishtar dust daari?","italiano":"Quale ti piace di più?","tts_fa":"کدوم رو بیشتر دوست داری؟"},
    "opzioni":[
     {"finglish":"be nazaram, in az un behtare.","italiano":"Secondo me, questo è meglio di quello.","nota_it":"Confronto completo: be nazaram (opinione) + az (di) + behtare (è meglio). Si può dire anche in behtarin-e se è proprio il migliore di tutti.","tts_fa":"به نظرم، این از اون بهتره.","reazione":{"nome":"Elham","genere":"femminile","finglish":"manam movaafegham!","italiano":"Anch'io sono d'accordo!","tts_fa":"منم موافقم!"}},
     {"finglish":"in khube.","italiano":"Questo va bene.","nota_it":"Corretto ma senza confronto: khube dice solo che va bene, non che è meglio dell'altro. Aggiungi az un behtare.","tts_fa":"این خوبه.","reazione":{"nome":"Elham","genere":"femminile","finglish":"az un behtare?","italiano":"È meglio di quello?","tts_fa":"از اون بهتره؟"}},
     {"finglish":"in bozorgtar-e.","italiano":"Questo è più grande.","nota_it":"Bozorgtar parla di grandezza, non di gusto: per un tè serve behtare (meglio) o bishtar dust daaram (mi piace di più).","tts_fa":"این بزرگ‌تره.","reazione":{"nome":"Elham","genere":"femminile","finglish":"bozorgtar? chaai?","italiano":"Più grande? Il tè?","tts_fa":"بزرگ‌تر؟ چایی؟"}},
    ]},
   {"situazione_it":"Scegli tra una cosa economica e una bella: dillo con un confronto gentile.",
    "battuta":{"nome":"Elham","genere":"femminile","finglish":"in yaa un?","italiano":"Questo o quello?","tts_fa":"این یا اون؟"},
    "opzioni":[
     {"finglish":"in arzuntar-e, vali un qashangtar-e.","italiano":"Questo è più economico, ma quello è più bello.","nota_it":"Due -tar in una frase con vali (ma): confronti prezzo e bellezza senza decidere in modo brusco.","tts_fa":"این ارزون‌تره، ولی اون قشنگ‌تره.","reazione":{"nome":"Elham","genere":"femminile","finglish":"shaayad hagh baa to baashe.","italiano":"Forse hai ragione tu.","tts_fa":"شاید حق با تو باشه."}},
     {"finglish":"in arzun-e.","italiano":"Questo è economico.","nota_it":"Vero, ma manca il confronto: arzuntar-e dice più economico dell'altro, e vali aggiunge l'altra faccia.","tts_fa":"این ارزونه.","reazione":{"nome":"Elham","genere":"femminile","finglish":"vali un qashangtar-e.","italiano":"Ma quello è più bello.","tts_fa":"ولی اون قشنگ‌تره."}},
     {"finglish":"hichkodum.","italiano":"Nessuno dei due.","nota_it":"Rifiuto secco: se davvero non ti piacciono, ammorbidisci con be nazaram e un motivo, come ieri.","tts_fa":"هیچ‌کدوم.","reazione":{"nome":"Elham","genere":"femminile","finglish":"cheraa? nazaret chie?","italiano":"Perché? Qual è la tua opinione?","tts_fa":"چرا؟ نظرت چیه؟"}},
    ]},
  ],
  "frasi":frasi,
  "pattern":{"testo_it":"Confronto in una mossa: aggettivo + -tar (più) e az (di): in az un behtare = questo è meglio di quello. Il migliore di tutti: -tarin → behtarin. Domanda chiave: kodum ro bishtar dust daari? (quale ti piace di più?)."},
  "cultura":{"titolo_it":"Confrontare senza offendere",
   "testo_it":"Al bazaar il confronto è un'arte: si guarda, si assaggia, si dice «in arzuntar-e, vali un qashangtar-e» (questo è più economico, ma quello è più bello) e si lascia che il venditore risponda. Dire behtarin (il migliore) è un complimento forte: riservalo a ciò che ami davvero, come il chaai di casa di Elham. E quando qualcuno ti offre il meglio, il taarof vuole che tu prima rifiuti con garbo e poi accetti sorridendo.",
   "espressione":{"finglish":"behtarin chaai","italiano":"il tè migliore","nota_it":"Behtarin + nome: il migliore. Un complimento che fa sempre piacere a chi ti ospita.","tts_fa":"بهترین چایی"}},
  "quiz":{
   "mattina": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3)],[]),
   "pomeriggio": sum([q(frasi[i],[frasi[(i+1)%6],frasi[(i+2)%6],frasi[(i+3)%6]]) for i in range(3,6)],[]),
   "sera":[
    {"tipo":"order","consegna_it":"Metti le parole in ordine","risposta":"in az un behtare","opzioni":["in","az","un","behtare"],"spiegazione_it":frasi[0]['nota_it'],"tts_fa":frasi[0]['tts_fa'],"voce":frasi[0]['voce']},
    {"tipo":"type","consegna_it":"Traduci: «quale ti piace di più?»","risposta":frasi[5]['finglish'],"opzioni":[],"spiegazione_it":frasi[5]['nota_it'],"tts_fa":frasi[5]['tts_fa'],"voce":frasi[5]['voce']},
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
d['seedVersion']=8
json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)
print('ok lessons',len(d['lessons']),'phrases',len(d['phrases']))
