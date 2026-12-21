#!/usr/bin/env python3
"""v3.11: glossario parola->italiano per le parole cliccabili (tipo Duolingo).
Scrive seed['gloss'] in data/seed.json e alza seedVersion.
Il job quotidiano: aggiungere qui (o direttamente in seed.gloss) le
parole nuove di ogni lezione, poi rieseguire/controllare copertura.
Copertura misurata su tutti i token `finglish` del seed."""
import json, re, collections, pathlib, gzip, base64

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEED = ROOT / 'data' / 'seed.json'

GLOSS = {
 # pronomi, particelle, funzione
 'man': 'io', 'to': 'tu', 'shomaa': 'Lei / voi', 'in': 'questo', 'un': 'quello',
 'aan': 'quello (formale)', 'manam': "anch'io", 'mani': 'sei mio…', 'manid': 'siete miei…',
 'ro': 'il/la… (oggetto)', 'raa': 'il/la… (oggetto, formale)',
 'az': 'da / di', 'baa': 'con', 'be': 'a / in', 'dar': 'in / a (formale)',
 'taa': 'fino a', 'baraaye': 'per', 'baraye': 'per', 'baraat': 'per te',
 'va': 'e (formale)', 'o': 'e', 'ham': 'anche', 'vali': 'ma', 'ammaa': 'ma',
 'chon': 'perché (motivo)', 'ke': 'che', 'pas': 'allora / quindi',
 'yaa': 'o / oppure', 'na': 'no / non', 'hich': 'nessuno / niente',
 'hichi': 'niente', 'hichkodum': 'nessuno dei due', 'faghat': 'solo',
 'aare': 'sì', 'bale': 'sì (formale)', 'shaayad': 'forse', 'haatman': 'di sicuro', 'dige': 'più / altro',
 'hanooz': 'ancora', 'taaze': 'appena / fresco', 'aval': 'prima / primo',
 'baashad': 'sia (formale)', 'ye': 'un / una', 'yek': 'un / uno',
 'chi': 'cosa', 'che': 'che / cosa', 'chie': "cos'è", 'chi-ye': "cos'è / chi è",
 'chi-kaar': 'cosa (fare)', 'kojaa': 'dove', 'kojaa-i': 'dove sei',
 'key': 'quando', 'cheraa': 'perché?', 'chand': 'quanto / quanti',
 'chande': "quant'è / quanto costa", 'kodum': 'quale', 'kodoom': 'quale',
 'kodaam': 'quale (formale)', 'chetori': 'come stai', 'chetor': 'come',
 'chetorid': 'come sta (Lei)', 'chetore': 'come sta (lui/lei)',
 'chetoran': 'come stanno', "e'": 'eh?', 'vaay': 'oh!',
 # essere / avere / volere / dovere
 'ast': 'è', 'hastam': 'sono', 'hastid': 'è / siete (Lei)', 'nist': "non è / non c'è",
 'nistam': 'non sono', 'khubam': 'sto bene', 'khubi': 'stai bene?',
 'khubid': 'sta bene? (Lei)', 'khuban': 'stanno bene',
 'khube': 'è buono / va bene', 'khub': 'bene / buono',
 'daaram': 'ho', 'daari': 'hai', 'daarid': 'avete / ha (Lei)',
 'daare': 'ha', 'daarad': 'ha (formale)', 'nadaare': 'non ha',
 'nadaarad': 'non ha (formale)', 'daashte': 'abbia avuto',
 'mikhaam': 'voglio', 'mikhaaham': 'voglio (formale)',
 'mikhaai': 'vuoi', 'mikhaay': 'vuoi', 'mikhaaid': 'volete',
 'mikhaad': 'vuole', 'mikhaahad': 'vuole (formale)', 'mikhaaim': 'vogliamo',
 'nemikhaam': 'non voglio', 'nemikhaaham': 'non voglio (formale)',
 'baayad': 'devo / si deve', 'nabayad': 'non devo / non si deve',
 'laazem': 'necessario (laazem nist = non serve)',
 'mishe': 'diventa / si può', 'mishavad': 'diventa / si può (formale)',
 'misham': 'divento / scendo', 'mishavam': 'divento / scendo (formale)',
 'mishim': 'diventiamo / scendiamo', 'shodam': 'sono diventato/a',
 'sham': 'divento (bidar sham = svegliarmi)', 'shim': 'diventiamo',
 'shavam': 'diventi (formale)', 'bud': 'era', 'budam': 'ero', 'budi': 'eri',
 'baash': 'stai / sii', 'baashi': 'tu stia / sia', 'baashid': 'stiate / siate',
 'baashe': 'va bene / sia', 'aamaade-am': 'sono pronto/a',
 'haazer': 'pronto', 'haazere': 'è pronto',
 'movaafegh': "d'accordo", 'movaafegham': "sono d'accordo",
 'movafagh': 'riuscito (movafagh baashi = in bocca al lupo)',
 # verbi quotidiani
 'miraam': 'vado', 'miravam': 'vado (formale)', 'miri': 'vai',
 'mirid': 'andate', 'miravid': 'andate (formale)', 'mirim': 'andiamo',
 'nemiram': 'non vado', 'beram': 'vada / andare', 'beravam': 'vada (formale)',
 'berim': 'andiamo', 'berid': 'andate', 'boro': 'vai',
 'miyaam': 'vengo', 'miaayam': 'vengo (formale)', 'miyaay': 'vieni',
 'miyaad': 'viene', 'biya': 'vieni', 'biyaam': 'venga', 'biyaay': 'vieni',
 'biyaayin': 'venite', 'biyaaid': 'venite (formale)',
 'oomadam': 'sono arrivato/a', 'aamadam': 'sono arrivato/a (formale)',
 'oomadi': 'sei arrivato/a', 'oomadid': 'siete arrivati / benvenuti',
 'aamadid': 'siete arrivati (formale)', 'umadid': 'benvenuti',
 'oomadim': 'siamo arrivati', 'raftam': 'sono andato/a',
 'mikhunam': 'studio / leggo', 'mikhaanam': 'leggo / studio (formale)',
 'mikhuni': 'studi / leggi', 'khundam': 'ho studiato',
 'khundi': 'hai studiato', 'bekhunam': 'studi / legga',
 'bekhaanam': 'legga / studi (formale)',
 'mikonam': 'faccio', 'mikoni': 'fai', 'mikonid': 'fate',
 'konam': 'faccia (kaar konam = lavorare)', 'konid': 'fate',
 'kardam': 'ho fatto', 'kardi': 'hai fatto', 'nakon': 'non fare',
 'nakonid': 'non fate', 'nakone': 'non faccia (dastet dard nakone = grazie)',
 'mikhoram': 'mangio / bevo', 'mikhori': 'mangi / bevi',
 'mikhorim': 'mangiamo / beviamo', 'mikhorid': 'mangiate / bevete',
 'bokhor': 'mangia / bevi', 'bokhoram': 'mangi / beva',
 'bokhori': 'mangi / bevi', 'bokhorim': 'mangiamo / beviamo',
 'khordi': 'hai mangiato', 'khordid': 'avete mangiato',
 'nakhordam': 'non ho mangiato',
 'mipazam': 'cucino', 'mipazi': 'cucini', 'bepazam': 'cucini (voglio cucinare)',
 'pokhtam': 'ho cucinato',
 'bekhaabam': 'dorma (devo dormire)', 'bekhaabim': 'dormiamo',
 'bekharim': 'compriamo', 'bekharam': 'compro',
 'bebinim': 'guardiamo / vediamo', 'mibinim': 'guardiamo',
 'mifahmam': 'capisco', 'fekr': 'pensiero (fekr mikonam = penso)',
 'begu': 'di’', 'migam': 'dico', 'goft': 'ha detto', 'bepors': 'chiedi',
 'beshin': 'siediti', 'beshinam': 'mi sieda',
 'miyaaram': 'porto', 'biyaaram': 'porto', 'biaavaram': 'porto (formale)',
 'miaavaram': 'porto (formale)', 'begir': 'prendi', 'bedid': 'date / dia',
 'gereftam': 'ho preso', 'gerefte': 'preso / giù (delam gerefte)',
 'midaam': 'do / pago', 'midaham': 'do (formale)',
 'mifrestam': 'mando', 'komak': 'aiuto', 'negah': 'sguardo / fermo (negah daar = fermati)',
 'daar': 'tieni / ferma', 'peyaade': 'a piedi / scendo',
 'mimunim': 'restiamo', 'bemunim': 'restiamo', 'montazeretam': 'ti aspetto',
 'begzare': 'passi (khosh begzare = divertiti)',
 'begzarad': 'passi (formale)', 'gozasht': 'è passato (khosh gozasht = ti sei divertito)',
 'keshidi': 'hai fatto fatica (zahmat keshidi = ti sei disturbato)',
 'keshidid': 'vi siete disturbati',
 'chidi': 'hai preparato', 'chidam': 'ho preparato',
 'sabr': 'pazienza (sabr konid = aspettate)',
 # persone / famiglia / nomi
 'elham': 'Elham', 'elham-e': 'è Elham', 'francesco': 'Francesco',
 'francesco-e': 'è Francesco', 'omid': 'Omid (nome) / speranza',
 'hafez': 'Hafez (poeta)', 'shiraaz': 'Shiraz', 'valiasr': 'Valiasr (piazza/via)',
 'italiaa': 'Italia', 'italiaa-am': "sono italiano/a, dall'Italia",
 'iraani': 'iraniano / persiano',
 'khaanevaade': 'famiglia', 'khaanevaade-t': 'la tua famiglia',
 'maadar': 'madre', 'maadar-e': 'madre', 'maadaram': 'mia madre',
 'maadaram-e': 'è mia madre', 'maadaret': 'tua madre',
 'maaman': 'mamma', 'maman': 'mamma', 'baabaa': 'papà',
 'pedar': 'padre', 'pedar-e': 'padre', 'pedaram': 'mio padre',
 'pedaram-e': 'è mio padre', 'pedaret': 'tuo padre',
 'khaahar': 'sorella', 'baraadar': 'fratello',
 'dust': 'amico/a', 'doost': 'amico/a', 'dustam': 'il mio amico',
 'doostam-e': 'è mio amico / mia amica',
 'mehmun': 'ospite', 'mehmaan': 'ospite (formale)',
 'mehmoone': 'ospite di', 'mehmaan-e': 'ospite di',
 'esmam': 'il mio nome', 'esmet': 'il tuo nome', 'esmetun': 'il vostro nome',
 'esm-e': 'nome di', 'khodet': 'tu stesso', 'khodetune': 'è casa vostra',
 'jaan': 'anima / caro', 'joon': 'caro/a (affettuoso)',
 'delam': 'il mio cuore / voglia', 'delat': 'il tuo cuore / voglia',
 'dastet': 'la tua mano', 'dastetun': 'la vostra mano (formale)',
 'dard': 'dolore', 'hagh': 'ragione / diritto',
 'nazaram': 'la mia opinione (be nazaram = secondo me)',
 'nazaret': 'la tua opinione', 'nazar-e': 'opinione di',
 'khaabam': 'il mio sonno (khaabam miyaad = ho sonno)',
 # saluti / cortesia / cultura
 'salaam': 'ciao', 'khodaahaafez': 'arrivederci', 'merci': 'grazie',
 'mamnunam': 'grazie (molto)', 'lotfan': 'per favore', 'lotf': 'gentilezza',
 'bebakhshid': 'scusi / scusa', 'befarmayid': 'prego (formale)',
 'chashm': 'certo / volentieri', 'aafarin': 'bravo/a',
 'khoshbakhtam': 'piacere (di conoscerti)', 'khosh': 'piacevole / ben-',
 'bekheir': 'bene / buono (sobh bekheir = buongiorno)',
 'sobh': 'mattina', 'shab': 'notte / sera', 'shab-e': 'notte di',
 'khabar': 'notizia / novità', 'khabari': 'novità (khabari nist = nessuna novità)',
 'mobarak': 'auguri / buon…', 'nowruz': 'Nowruz (capodanno persiano)',
 'nowruze': 'è Nowruz', 'nowruz-e': 'Nowruz a…', 'haft-sin': 'haft-sin (tavola di Nowruz)',
 'sabze': 'germogli (haft-sin)', 'sekke': 'moneta',
 'sizdah': 'tredici', 'bedar': 'fuori (Sizdah Bedar)',
 'yaldaa': 'Yalda (notte più lunga)', 'faal-e': 'responso di',
 'taarof': 'taarof (cerimonie di cortesia)', "ta'arof": 'taarof (cerimonie)',
 'qaabeli': 'poca cosa (qaabeli nadaare = figurati)',
 'ghaabeli': 'poca cosa', 'ghaabel-e': 'degno di',
 'nooshe': 'buon… (nooshe jaan = buon appetito)',
 'noosh-e': 'salute di (noosh-e joon)', 'aafiyat': 'salute (ti faccia bene)',
 'salaamat': 'salute / benessere', 'salaamati': 'salute (alla salute!)',
 'khodaa': 'Dio', 'shokr': 'grazie / lode (khodaa ro shokr)',
 'ghorbunet': 'ti voglio bene (lett. mi sacrifico per te)',
 'ghorbunetun': 'vi voglio bene (formale)',
 'zahmat': 'disturbo / fatica', 'beh-beh': 'che meraviglia',
 'raahat': 'comodo / tranquillo', 'aaraam': 'tranquillo',
 'aaraame': 'è tranquillo', 'rasmi': 'formale / ufficiale',
 'aali-e': 'è perfetto', 'dorost': 'giusto', 'doroste': 'è giusto',
 # casa / luoghi / cose
 'khune': 'casa', 'khaane': 'casa (formale)', 'khune-am': 'sono a casa / casa mia',
 'khune-i': 'sei a casa', 'khune-ye': 'casa di',
 'khune-tekaani': 'pulizie di primavera',
 'injaa': 'qui', 'inja': 'qui', 'haminjaa': 'proprio qui', 'oonjaa': 'là',
 'tu': 'dentro', 'birun': 'fuori', 'bazaar': 'bazaar / mercato',
 'baazaar': 'bazaar (formale)', 'bazaar-e': 'bazaar di',
 'meydoon': 'piazza', 'meydoon-e': 'piazza di', 'meydaan-e': 'piazza di (formale)',
 'shahr-e': 'città di', 'raast': 'destra / giusto', 'raast-e': 'è a destra',
 'chap': 'sinistra', 'mostaghim': 'dritto', 'baaz': 'aperto',
 'baaze': 'è aperta', 'pahn-e': 'è stesa', 'sofreh': 'tovaglia (del pasto)',
 'film': 'film', 'film-e': 'film', 'aks': 'foto', 'kaadu': 'regalo',
 'kaadu-e': 'è un regalo', 'gol': 'fiore', 'she\'re': 'è poesia',
 'dars': 'lezione / studio', 'emtehaan': 'esame', 'kaar': 'lavoro',
 'safar': 'viaggio', "ta'tilaat": 'vacanze', 'hesaab': 'conto',
 'gheymat': 'prezzo', 'toman': 'toman (valuta)', 'tomane': 'è … toman (costa)',
 'kilo': 'chilo', 'nim': 'mezzo', 'kam': 'poco', 'kam-e': 'è poco / un po’',
 'kami': 'un po’', 'kemi': 'un po’ (formale)', 'bishtar': 'di più',
 'hame': 'tutto / tutti', 'chiz': 'cosa', 'chizi': 'qualcosa',
 # cibo
 'chaai': 'tè', 'chaai-e': 'tè', 'ghahve': 'caffè', 'aab': 'acqua',
 'shir': 'latte', 'bedoon-e': 'senza', 'ghazaa': 'cibo',
 'ghazaa-ye': 'cibo di…', 'sobhune': 'colazione',
 'sobhaane': 'colazione (formale)', 'shirini': 'dolci / pasticcini',
 'sib': 'mela', 'anaar': 'melograno', "za'feraan": 'zafferano',
 'ghorme-sabzi': 'ghorme-sabzi (stufato di erbe)',
 'tahdig': 'tahdig (crosta dorata del riso)', 'berenj': 'riso',
 'morgh': 'pollo', 'nabat': 'nabat (zucchero candito)',
 'khoshmaze': 'delizioso', 'khoshmaze-i': 'delizioso',
 'khoshmaze-st': 'è delizioso', 'mored-e': 'preferito',
 'alaaqame': 'mi piace (preferito)',
 # aggettivi / stati
 'bozorg': 'grande', 'bozorgtar': 'più grande', 'bozorgtar-e': 'è più grande',
 'behtar': 'meglio', 'behtare': 'è meglio', 'behtarin': 'il migliore',
 'behtarin-e': 'è il migliore', 'arzoone': 'è economico',
 'arzun-e': 'è economico', 'arzoontar': 'più economico',
 'arzaantar': 'più economico (formale)', 'arzuntar-e': 'è più economico',
 'geroone': 'è caro', 'geraan': 'caro (formale)',
 'qashangtar': 'più bello', 'qashangtar-e': 'è più bello',
 'javuntar-i': 'sei più giovane', 'javaantar': 'più giovane (formale)',
 'tamiz': 'pulito', 'tamize': 'è pulito', 'kutaah': 'corto',
 'tulani-e': 'è lungo', 'sard': 'freddo', 'tanhaa': 'da solo/a',
 'kheyli': 'molto', 'khaste-am': 'sono stanco/a', 'khaste-i': 'sei stanco/a',
 'teshne-am': 'ho sete', 'gorosne-am': 'ho fame', 'seer': 'sazio',
 'seeram': 'sono sazio/a', 'naraahati': 'sei triste',
 'naraahatam': 'sono triste', 'bidar': 'sveglio',
 'havaa': 'tempo (meteo) / aria', 'abri': 'nuvoloso', 'abri-e': 'è nuvoloso',
 'dir': 'tardi', 'zud': 'presto / in fretta',
 # tempo / numeri
 'emruz': 'oggi', 'emrooz': 'oggi', 'diruz': 'ieri', 'fardaa': 'domani',
 'emshab': 'stasera / stanotte', 'alaan': 'adesso / ora',
 'saal-e': 'anno', 'saalete': 'hai … anni', 'no': 'nuovo',
 'tavalodam': 'il mio compleanno', 'tavalodet': 'il tuo compleanno',
 "saa'ati": 'ora (che saa’ati = a che ora)', "saa'at-e": 'ora di (che ore sono)',
 'ruzi-e': 'giorno è',
 'do': 'due', 'se': 'tre', 'chahaar': 'quattro', 'panj': 'cinque',
 'shesh': 'sei', 'haft': 'sette', 'hasht': 'otto', 'noh': 'nove',
 'dah': 'dieci', 'bist': 'venti', 'hezaar': 'mille',
 "ba'd": 'dopo', "ba'dan": 'dopo',
 # forme con copula/possessivo frequenti
 'to-st': 'è tuo / per te', 'to-e': 'è tuo / con te',
 'maast': 'è nostro (ospite)',
 # giorno 17: raccontare
 'daastaan': 'storia / racconto', 'daastaan-e': 'storia di…', "ta'rif": 'racconto (ta’rif kon = racconta)',
 'kon': 'fa’ / fai (tu)', 'shod': 'è successo / è diventato',
 'sepas': 'poi (formale)', 'befarmaaid': 'prego, dica (Lei)',
 'miguyam': 'dico (formale)', 'shenidam': 'ho sentito / ascoltato',
 'zibaa': 'bello/a (formale)', 'aakhar': 'fine / alla fine',
 'paayaan': 'fine (formale)', 'khandidim': 'abbiamo riso',
 'khordim': 'abbiamo bevuto / mangiato', 'raftim': 'siamo andati',
 'qashang': 'bello/a', 'qesse': 'fiaba', 'mikonam': 'faccio',
 'unjaa': 'lì / là', 'khoshhaal': 'contento/a',
 # giorno 18: motivi con chon/pas
 'qashange': 'è bello/a', 'daastaanesh': 'la sua storia',
 'daastaanash': 'la sua storia (formale)', 'zibaast': 'è bello/a (formale)',
 'aaraamam': 'mi (rende tranquillo)', 'mikone': 'fa (parlato)',
 'mikonad': 'fa (formale)', 'mimunam': 'resto', 'mimaanam': 'resto (formale)',
 'naraahat': 'triste / preoccupato', 'benushim': 'beviamo (formale)',
 'age': 'se', 'agar': 'se (formale)', 'esteraahat': 'riposo',
 'ostaad': 'professore', 'khaste': 'stanco/a',
 # giorno 19: Shab-e Yalda
 'deraaztarin': 'il più lungo', 'saal': 'anno', 'saale': "è … dell'anno",
 'hendevune': 'anguria', 'hendevaane': 'anguria (formale)', 'ru-ye': 'sopra',
 'sofreh-st': 'è sulla sofreh', 'gozaashtam': 'ho messo',
 'aajil': 'ajil (frutta secca e noci)', 'bokhorid': 'mangiate / mangi (Lei)',
 'zemestaan': 'inverno', 'divaan-e': 'Divan (libro di poesie) di',
 'yaldaat': 'la tua Yalda', 'yaldaa-ye': 'Yalda di', 'yaldaa-st': 'è Yalda',
 'mikhaabim': 'dormiamo', 'mikhaabam': 'dormo', 'mikhunim': 'leggiamo',
 'mikhaanim': 'leggiamo (formale)', 'hast': "c'è / è",
 'migirim': 'prendiamo / facciamo', 'begim': 'diciamo', 'rasmi-e': 'è formale',
 'haafez': 'Hafez (poeta)', 'miram': 'vado', 'umadi': 'sei arrivato/a',
}

def tokens(seed):
    phrases = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == 'finglish' and isinstance(v, str):
                    phrases.append(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(seed)
    tok = collections.Counter()
    for p in set(phrases):
        for w in re.findall(r"[A-Za-zÀ-ÿ']+(?:-[A-Za-zÀ-ÿ']+)*", p):
            tok[w.lower()] += 1
    return tok

if __name__ == '__main__':
    seed = json.loads(SEED.read_text(encoding='utf-8'))
    tok = tokens(seed)
    missing = sorted(set(tok) - set(GLOSS))
    extra = sorted(set(GLOSS) - set(tok))
    covered = sum(c for w, c in tok.items() if w in GLOSS)
    print(f"token unici {len(tok)} glossati {len(tok)-len(missing)} "
          f"({(len(tok)-len(missing))/len(tok)*100:.1f}%) occorrenze {covered}/{sum(tok.values())} "
          f"({covered/sum(tok.values())*100:.1f}%)")
    print('mancanti:', missing)
    print('extra (non nel seed):', extra)
    seed['gloss'] = dict(sorted(GLOSS.items()))
    if seed.get('seedVersion', 0) < 10:
        seed['seedVersion'] = 10
    SEED.write_text(json.dumps(seed, ensure_ascii=False, indent=1), encoding='utf-8')
    pack = {'gz': base64.b64encode(
        gzip.compress(json.dumps(seed, ensure_ascii=False).encode('utf-8'))).decode()}
    (ROOT / 'data' / 'seed.pack.json').write_text(json.dumps(pack), encoding='utf-8')
    print('seedVersion', seed['seedVersion'], 'gloss entries', len(seed['gloss']))
