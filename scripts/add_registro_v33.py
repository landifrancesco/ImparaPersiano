#!/usr/bin/env python3
"""v3.3: ripristina il registro Formale / Informale / Entrambi.

Aggiunge a ogni frase chiave (content.frasi di ogni lezione e carte
top-level phrases che coincidono):
  registro: 'informale' | 'formale' | 'entrambi'  (registro della frase base)
  variante: {registro, finglish, tts_fa}          (l'altra forma, se diversa)
  nota_registro: quando si usa ciascuna forma
Tagga anche le battute dei dialoghi con registro informale/formale
(solo dove il marcatore è chiaro) per il badge nelle Storie.
seedVersion 5 -> 6. Idempotente. Audio: scripts/generate_audio.py.
"""
import base64
import gzip
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# finglish base -> (registro_base, variante_registro, variante_finglish,
#                   variante_tts_fa, nota_registro)
# variante None = uguale nei due registri.
GENERIC = ("Stessa frase, due forme: quella corta è il parlato di ogni "
           "giorno con amici e famiglia; quella per intero suona più "
           "formale, da sconosciuti, lavoro o persone più grandi.")
TU_LEI = ("Con -i parli a un amico (to = tu); con -id e shomaa dai del "
          "Lei: sconosciuti, professori, persone più grandi.")
COPPIE = {
    # Giorno 1 — Saluti
    "salaam!": ("entrambi", None, None, None,
                "Salaam va bene sempre: amici, sconosciuti, chiunque."),
    "khubi? che khabar?": ("informale", "formale", "shomaa khubid? che khabar?",
                           "شما خوبید؟ چه خبر؟", TU_LEI),
    "merci, khubam": ("informale", "formale", "mamnunam, khubam",
                      "ممنونم، خوبم",
                      "Merci è il grazie di ogni giorno; mamnunam è più "
                      "caldo e rispettoso, per chi non conosci bene."),
    "to chetori?": ("informale", "formale", "shomaa chetor hastid?",
                    "شما چطور هستید؟",
                    "To chetori? tra amici. Shomaa chetor hastid? è il "
                    "«Lei come sta?»: professore, anziani, sconosciuti."),
    "sobh bekheir": ("entrambi", None, None, None,
                     "Buongiorno uguale per tutti, amici e sconosciuti."),
    "khodaahaafez": ("entrambi", None, None, None,
                     "Arrivederci uguale per tutti."),
    # Giorno 2 — Bar
    "yek ghahve mikhaam, lotfan": ("informale", "formale",
        "yek ghahve mikhaaham, lotfan", "یک قهوه می‌خواهم، لطفاً", GENERIC),
    "man ghahve ro kheyli doost daaram": ("informale", "formale",
        "man ghahve raa kheyli doost daaram", "من قهوه را خیلی دوست دارم",
        "Ro è la forma parlata; raa è quella per intero, formale e scritta."),
    "chaai mikhori yaa ghahve?": ("informale", "formale",
        "chaai mikhorid yaa ghahve?", "چایی می‌خورید یا قهوه؟", TU_LEI),
    "teshne-am, aab mikhaam": ("informale", "formale",
        "teshne-am, aab mikhaaham", "تشنه‌ام، آب می‌خواهم", GENERIC),
    "bedoon-e shir, merci": ("informale", "formale",
        "bedoon-e shir, mamnunam", "بدون شیر، ممنونم",
        "Merci tra amici e al bar; mamnunam più rispettoso."),
    "hesaab chande?": ("informale", "formale", "hesaab chand ast?",
                       "حساب چند است؟",
                       "Chande è parlato; chand ast è per intero, formale."),
    # Giorno 3 — Mercato
    "yek, do, se, chahaar, panj": ("entrambi", None, None, None,
                                   "I numeri non cambiano mai registro."),
    "shesh, haft, hasht, noh, dah": ("entrambi", None, None, None,
                                     "I numeri non cambiano mai registro."),
    "in chand tomane?": ("informale", "formale", "in chand toman ast?",
                         "این چند تومان است؟",
                         "Tomane parlato; toman ast per intero."),
    "yek kam geroone, arzoontar mishe?": ("informale", "formale",
        "kemi geraan ast, arzaantar mishavad?", "کمی گران است، ارزان‌تر می‌شود؟",
        "Al mercato si parla così, corto e gentile; la forma per intero "
        "suona da libro o da ufficio."),
    "nim kilo mikhaam, lotfan": ("informale", "formale",
        "nim kilo mikhaaham, lotfan", "نیم کیلو می‌خواهم، لطفاً", GENERIC),
    # Giorno 4 — Taxi (base già gentile/formale col tassista)
    "kojaa mirid?": ("formale", "informale", "kojaa miri?", "کجا می‌ری؟",
                     "Mirid è il Lei (tassista, sconosciuti); miri è il tu, "
                     "solo tra amici."),
    "taa meydoon-e Valiasr chand tomane?": ("informale", "formale",
        "taa meydaan-e Valiasr chand toman ast?", "تا میدان ولیعصر چند تومان است؟",
        "Meydoon e tomane sono parlati; meydaan e toman ast per intero."),
    "mostaghim berid, lotfan": ("formale", "informale",
        "mostaghim boro, lotfan", "مستقیم برو، لطفاً",
        "Berid col tassista (Lei); boro solo con un amico."),
    "injaa negah daarid, lotfan": ("formale", "informale",
        "injaa negah daar, lotfan", "اینجا نگه دار، لطفاً",
        "Daarid col tassista (Lei); daar con un amico."),
    "haminjaa peyaade misham, merci": ("informale", "formale",
        "haminjaa peyaade mishavam, mamnunam", "همین‌جا پیاده می‌شوم، ممنونم",
        GENERIC),
    # Giorno 5 — Famiglia
    "esmam Elham-e": ("informale", "formale", "esm-e man Elham ast",
                      "اسم من الهام است",
                      "Esmam...-e è parlato; esm-e man... ast è per intero, "
                      "da presentazione formale."),
    "az Italiaa oomadam": ("informale", "formale", "az Italiaa aamadam",
                           "از ایتالیا آمدم",
                           "Oomadam è parlato; aamadam per intero."),
    "khoshbakhtam!": ("entrambi", None, None, None,
                      "Piacere! Uguale con tutti, è già gentile."),
    "in maadaram-e, in pedaram-e": ("informale", "formale",
        "in maadar-e man ast, in pedar-e man ast",
        "این مادر من است، این پدر من است", GENERIC),
    "yek khaahar o yek baraadar daaram": ("informale", "formale",
        "yek khaahar va yek baraadar daaram", "یک خواهر و یک برادر دارم",
        "O è l'«e» parlato; va è quello per intero, formale e scritto."),
    # Giorno 6 — Casa
    "emruz khune-am": ("informale", "formale", "emruz dar khaane hastam",
                       "امروز در خانه هستم",
                       "Khune-am tra amici; dar khaane hastam per intero, "
                       "formale e scritto."),
    "sobhune khordi?": ("informale", "formale", "sobhaane khordid?",
                        "صبحانه خوردید؟", TU_LEI),
    "hanooz nakhordam": ("entrambi", None, None, None,
                         "Al passato io-forma non cambia: uguale per tutti."),
    "khune ro tamiz kardam": ("informale", "formale",
        "khaane raa tamiz kardam", "خانه را تمیز کردم",
        "Khune ro parlato; khaane raa per intero."),
    "khaste-am, beshinam?": ("entrambi", None, None, None,
                             "Uguale nei due registri."),
    "chaai miyaaram": ("informale", "formale", "chaai miaavaram",
                       "چایی می‌آورم", GENERIC),
    # Giorno 7 — Mangiare
    "ghazaa haazere": ("informale", "formale", "ghazaa haazer ast",
                       "غذا حاضر است",
                       "-e è l'«è» parlato; ast è per intero, formale."),
    "kheyli khoshmaze-st": ("informale", "formale",
        "kheyli khoshmaze ast", "خیلی خوشمزه است",
        "-st parlato; ast per intero."),
    "dastet dard nakone": ("informale", "formale",
        "dastetun dard nakone", "دستتون درد نکنه",
        "Dastet a un amico che ha cucinato; dastetun a Maman, ospiti, "
        "persone più grandi: è il grazie di rispetto."),
    "nooshe jaan!": ("entrambi", None, None, None,
                     "Buon appetito uguale per tutti."),
    "seer shodam, merci": ("informale", "formale",
        "seer shodam, mamnunam", "سیر شدم، ممنونم",
        "Merci tra amici; mamnunam a chi ti ha ospitato, più rispettoso."),
    "taarof nakon!": ("informale", "formale", "taarof nakonid!",
                      "تعارف نکنید!",
                      "Nakon a un amico; nakonid dando del Lei."),
    # Giorno 8 — Viaggiare
    "kojaa miri?": ("informale", "formale", "kojaa miravid?",
                    "کجا می‌روید؟",
                    "Miri tra amici; miravid è il Lei: sconosciuti, "
                    "professori, anziani."),
    "miraam Shiraaz": ("informale", "formale", "be Shiraaz miravam",
                       "به شیراز می‌روم", GENERIC),
    "safar ro dust daaram": ("informale", "formale",
        "safar raa doost daaram", "سفر را دوست دارم",
        "Ro parlato; raa per intero."),
    "fardaa sobh miraam": ("informale", "formale", "fardaa sobh miravam",
                           "فردا صبح می‌روم", GENERIC),
    "safar bekheir!": ("entrambi", None, None, None,
                       "Buon viaggio uguale per tutti."),
    "khosh begzare!": ("informale", "formale", "khosh begzarad!",
                       "خوش بگذرد!",
                       "Begzare tra amici; begzarad per intero, più formale."),
    # Giorno 9 — Adesso
    "daari chi-kaar mikoni?": ("informale", "formale",
        "daarid che kaar mikonid?", "دارید چه کار می‌کنید؟", TU_LEI),
    "daaram dars mikhunam": ("informale", "formale",
        "daaram dars mikhaanam", "دارم درس می‌خوانم", GENERIC),
    "daaram ghazaa mipazam": ("entrambi", None, None, None,
                              "Mipazam non si accorcia: uguale per tutti."),
    "alaan khune-am": ("informale", "formale", "alaan dar khaane hastam",
                       "الان در خانه هستم",
                       "Khune-am tra amici; dar khaane hastam per intero."),
    "daaram miyaam": ("informale", "formale", "daaram miaayam",
                      "دارم می‌آیم", GENERIC),
    "zud biya!": ("informale", "formale", "zud biyaaid!", "زود بیایید!",
                  "Biya a un amico; biyaaid dando del Lei (o a più persone)."),
    # Giorno 10 — Ieri e domani
    "diruz khune budam": ("informale", "formale", "diruz dar khaane budam",
                          "دیروز در خانه بودم", GENERIC),
    "ghazaa pokhtam": ("entrambi", None, None, None,
                       "Passato io-forma: uguale per tutti."),
    "baa dustam birun raftam": ("entrambi", None, None, None,
                                "Uguale nei due registri."),
    "khosh gozasht?": ("informale", "formale", "be shomaa khosh gozasht?",
                       "به شما خوش گذشت؟",
                       "A un amico basta khosh gozasht?; con shomaa dai "
                       "del Lei a chi non conosci bene."),
    "fardaa miraam bazaar": ("informale", "formale",
        "fardaa be baazaar miravam", "فردا به بازار می‌روم", GENERIC),
    "che saa'ati?": ("entrambi", None, None, None,
                     "A che ora? Uguale per tutti."),
    # Giorno 11 — Nowruz
    "nowruz mobarak!": ("entrambi", None, None, None,
                        "Auguri uguali per tutti, dal vicino al professore."),
    "saal-e no mobarak!": ("entrambi", None, None, None,
                           "Auguri uguali per tutti."),
    "haft-sin chidam": ("entrambi", None, None, None,
                        "Passato io-forma: uguale per tutti."),
    "baraat kaadu gereftam": ("informale", "formale",
        "baraaye shomaa kaadu gereftam", "برای شما کادو گرفتم",
        "Baraat = per te, tra amici; baraaye shomaa = per Lei, con rispetto."),
    "cheraa zahmat keshidi?": ("informale", "formale",
        "cheraa zahmat keshidid?", "چرا زحمت کشیدید؟", TU_LEI),
    "qaabeli nadaare": ("informale", "formale", "qaabeli nadaarad",
                        "قابلی ندارد",
                        "Nadaare parlato; nadaarad per intero."),
    # Giorno 12 — Devo
    "baayad dars bekhunam": ("informale", "formale",
        "baayad dars bekhaanam", "باید درس بخوانم", GENERIC),
    "chon fardaa emtehaan daaram": ("entrambi", None, None, None,
                                    "Uguale nei due registri."),
    "nabayad dir bekhaabim": ("entrambi", None, None, None,
                              "Noi-forma: uguale per tutti."),
    "delam mikhaad birun beram": ("informale", "formale",
        "delam mikhaahad birun beravam", "دلم می‌خواهد بیرون بروم", GENERIC),
    "baayad zud bidar sham": ("informale", "formale",
        "baayad zud bidar shavam", "باید زود بیدار شوم", GENERIC),
    "movafagh baashi!": ("informale", "formale", "movafagh baashid!",
                         "موفق باشید!",
                         "Baashi a un amico; baashid dando del Lei."),
    # Giorno 13 — Voglio
    "mikhaam ghazaa bepazam": ("informale", "formale",
        "mikhaaham ghazaa bepazam", "می‌خواهم غذا بپزم", GENERIC),
    "nemikhaam birun beram": ("informale", "formale",
        "nemikhaaham birun beravam", "نمی‌خواهم بیرون بروم", GENERIC),
    "delam chaai mikhaad": ("informale", "formale",
        "delam chaai mikhaahad", "دلم چایی می‌خواهد", GENERIC),
    "chi bekharim?": ("entrambi", None, None, None,
                      "Noi-forma: uguale per tutti."),
    "man komak mikonam": ("entrambi", None, None, None,
                          "Uguale nei due registri."),
    "aamaade-am, berim!": ("entrambi", None, None, None,
                           "Berim (andiamo) è uguale per tutti."),
    # Giorno 14 — Ospiti
    "hichi, khabari nist": ("informale", "formale", "hich khabari nist",
                            "هیچ خبری نیست",
                            "Hichi è parlato e scherzoso, tra amici; hich "
                            "khabari nist è per intero, più neutro."),
    "havaa abri-e": ("informale", "formale", "havaa abri ast",
                     "هوا ابری است", "-e parlato; ast per intero."),
    "delam gerefte": ("informale", "formale", "delam gerefte ast",
                      "دلم گرفته است", GENERIC),
    "emshab mehmun daaram": ("informale", "formale",
        "emshab mehmaan daaram", "امشب مهمان دارم",
        "Mehmun parlato; mehmaan per intero."),
    "chi biyaaram?": ("informale", "formale", "che chizi biaavaram?",
                      "چه چیزی بیاورم؟", GENERIC),
    "hich chiz laazem nist": ("entrambi", None, None, None,
                              "Già per intero: uguale per tutti."),
    # Carte extra top-level (phrases) con differenza vera
    "chetori?": ("informale", "formale", "shomaa chetor hastid?",
                 "شما چطور هستید؟", TU_LEI),
    "shomaa chetorid?": ("formale", "informale", "chetori?", "چطوری؟",
                         "Chetorid è il Lei; chetori è il tu tra amici."),
    "esmet chie?": ("informale", "formale", "esmetun chie?",
                    "اسمتون چیه؟",
                    "Esmet a un amico; esmetun dando del Lei."),
    "khosh oomadi": ("informale", "formale", "khosh aamadid",
                     "خوش آمدید",
                     "Oomadi a un amico; aamadid a ospiti e persone più grandi."),
    "chaai mikhori?": ("informale", "formale", "chaai mikhorid?",
                       "چایی می‌خورید؟", TU_LEI),
    "ghazaa khordi?": ("informale", "formale", "ghazaa khordid?",
                       "غذا خوردید؟", TU_LEI),
    "mikhaam": ("informale", "formale", "mikhaaham", "می‌خواهم", GENERIC),
    "nemikhaam": ("informale", "formale", "nemikhaaham", "نمی‌خواهم", GENERIC),
    "delam mikhaad": ("informale", "formale", "delam mikhaahad",
                      "دلم می‌خواهد", GENERIC),
    "man baayad beram": ("informale", "formale", "man baayad beravam",
                         "من باید بروم", GENERIC),
    "baayad beram": ("informale", "formale", "baayad beravam",
                     "باید بروم", GENERIC),
    "khune": ("informale", "formale", "khaane", "خانه",
              "Khune a voce; khaane per intero, formale e scritto."),
    "mehmun": ("informale", "formale", "mehmaan", "مهمان",
               "Mehmun a voce; mehmaan per intero."),
    "sobhune": ("informale", "formale", "sobhaane", "صبحانه",
                "Sobhune a voce; sobhaane per intero."),
    "maaman": ("informale", "formale", "maadar", "مادر",
               "Maaman è mamma, affettuoso; maadar è madre, per intero."),
    "baabaa": ("informale", "formale", "pedar", "پدر",
               "Baabaa è papà, affettuoso; pedar è padre, per intero."),
    "dust": ("informale", "formale", "doost", "دوست",
             "Dust a voce; doost per intero."),
    "noosh-e joon!": ("informale", "formale", "nooshe jaan!", "نوش جان!",
                      "Joon è la forma affettuosa parlata; jaan per intero."),
    "ta'arof nakon, raahat baash!": ("informale", "formale",
        "taarof nakonid, raahat baashid!", "تعارف نکنید، راحت باشید!",
        TU_LEI),
    "man chaai ro kam doost daaram": ("informale", "formale",
        "man chaai raa kam doost daaram", "من چایی را کم دوست دارم",
        "Ro parlato; raa per intero."),
    "Elham chaai ro bishtar doost daare": ("informale", "formale",
        "Elham chaai raa bishtar doost daarad", "الهام چایی را بیشتر دوست دارد",
        "Ro e daare parlati; raa e daarad per intero."),
    "man hesaab ro midaam": ("informale", "formale",
        "man hesaab raa midaham", "من حساب را می‌دهم", GENERIC),
    "ghorbunet beram!": ("informale", "formale", "ghorbunetun beram!",
                         "قربونتون برم!",
                         "Ghorbunet a chi ami/ami molto; ghorbunetun con "
                         "rispetto, a persone più grandi."),
    "mehmoone mani": ("informale", "formale", "mehmaan-e man hastid",
                      "مهمان من هستید",
                      "Mehmoone mani tra amici («sei mio ospite»); con "
                      "shomaa e hastid dai del Lei."),
    "man az Italiaa-am": ("informale", "formale", "man az Italiaa hastam",
                          "من از ایتالیا هستم", GENERIC),
}

FORMALE_MARK = re.compile(
    r"\b(shomaa|mirid|berid|daarid|hastid|khordid|mikhorid|mikhaaid|"
    r"oomadid|aamadid|befarmayid|bedid|nakonid|biyaaid|miravid|"
    r"keshidid|baashid|chetorid|khubid)\b")
INFORMALE_MARK = re.compile(
    r"\b(to|chetori|khubi|miri|biya|beshin|bokhor|nakon|mikhaai|"
    r"mikhaay|mikhori|khordi|keshidi|baraat|dastet|esmet|khune|"
    r"sobhune|mehmun|hichi|miyaam|miraam|mikhaam|ro)\b")


def enrich(phrase):
    entry = COPPIE.get(phrase.get("finglish", ""))
    if not entry:
        return False
    base, var_reg, var_fa, var_tts, nota = entry
    phrase["registro"] = base
    phrase["nota_registro"] = nota
    if var_fa:
        variante = {"registro": var_reg, "finglish": var_fa, "tts_fa": var_tts}
        if phrase.get("voce"):
            variante["voce"] = phrase["voce"]
        phrase["variante"] = variante
    else:
        phrase.pop("variante", None)
    return True


def main():
    path = ROOT / "data/seed.json"
    seed = json.loads(path.read_text(encoding="utf-8"))
    n_frasi = n_coppie = n_dialogo = 0
    for lesson in seed["lessons"]:
        content = lesson["content"]
        for frase in content.get("frasi", []):
            if enrich(frase):
                n_frasi += 1
                if frase.get("variante"):
                    n_coppie += 1
            else:
                print("MANCA coppia per:", lesson["dayNumber"], frase.get("finglish"))
        for line in content.get("dialogo", []):
            text = line.get("finglish", "")
            if FORMALE_MARK.search(text):
                line["registro"] = "formale"
                n_dialogo += 1
            elif INFORMALE_MARK.search(text):
                line["registro"] = "informale"
                n_dialogo += 1
            else:
                line.pop("registro", None)
    n_cards = sum(1 for p in seed["phrases"] if enrich(p))
    seed["seedVersion"] = max(6, int(seed.get("seedVersion", 6)))
    path.write_text(json.dumps(seed, ensure_ascii=False, indent=1) + "\n",
                    encoding="utf-8")
    pack = {"gz": base64.b64encode(
        gzip.compress(json.dumps(seed, ensure_ascii=False).encode("utf-8"))).decode()}
    (ROOT / "data/seed.pack.json").write_text(json.dumps(pack), encoding="utf-8")
    print(f"seedVersion {seed['seedVersion']} frasi arricchite {n_frasi} "
          f"con coppia {n_coppie} carte {n_cards} battute taggate {n_dialogo}")


if __name__ == "__main__":
    main()
