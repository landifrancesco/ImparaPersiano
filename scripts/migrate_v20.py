#!/usr/bin/env python3
"""Migrazione contenuti v2.0: Francesco (non Reza), niente sistema registro.

Idempotente: rinomina il personaggio maschile, rimuove chiavi
registro/variante, elimina i quiz generati solo sul confronto di registro
e riscrive le note di registro come semplici note d'uso.
Aggiorna data/seed.json e data/seed.pack.json. L'audio va rigenerato con
scripts/generate_audio.py (le battute con Francesco hanno nuovi tts_fa).
"""
import base64
import gzip
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

REPLACEMENTS = [
    ("in Reza-st", "in Francesco-e"),
    ("Reza", "Francesco"),
    ("رضاست", "فرانچسکوئه"),
    ("رضا", "فرانچسکو"),
    # note d'uso senza etichette di registro
    ("Va bene sempre, formale e informale.", "Va bene sempre, con tutti."),
    ("come sta? (formale)", "come sta?"),
    ("grazie mille (formale)", "grazie mille"),
    ("Più caldo e formale di merci.", "Più caldo di merci."),
    ("Più formale/grato: mamnunam. Sepaas è letterario.",
     "Più caldo: mamnunam. Sepaas è letterario."),
    ("Informale (to = tu). Formale: shomaa chetorid?",
     "to = tu, tra amici. Con shomaa (Lei/voi): shomaa chetorid?"),
    ("Come dici «Tu come stai?» (informale)", "Come dici «Tu come stai?»"),
    ("evitala con sconosciuti e nelle situazioni formali.",
     "evitala con sconosciuti."),
    ("Colloquiale con to (tu).", "Con to (tu), tra amici."),
    ("Formale con shomaa: chetor hastid?", "Con shomaa (Lei/voi): chetor hastid?"),
    ("Accoglienza calda, colloquiale.", "Accoglienza calda, tra amici."),
    ("Formale: khosh aamadid.", "Con ospiti e persone più grandi: khosh aamadid."),
    ("Colloquiale. Formale: esmetun chie?", "Tra amici. Con rispetto: esmetun chie?"),
    ("Formale: esmetun (il suo nome).", "Con rispetto: esmetun (il suo nome)."),
    ("Formale: mikhorid.", "Con shomaa: mikhorid."),
    ("Formale/scritto: sobhaane.", "Per intero: sobhaane."),
    ("Formale: mehmaan.", "Per intero: mehmaan."),
    ("Colloquiale di khaane.", "A voce: khune, da khaane."),
    ("Formale/scritto: khaane.", "Per intero: khaane."),
    ("Affettuoso; maadar è formale.", "Affettuoso; maadar è la parola piena."),
    ("Formale: maadar.", "Parola piena: maadar."),
    ("Affettuoso; pedar è formale.", "Affettuoso; pedar è la parola piena."),
    ("Formale: pedar.", "Parola piena: pedar."),
    ("Colloquiale di mikhaaham.", "A voce: mikhaam, da mikhaaham."),
    ("Formale: mikhaaham.", "Per intero: mikhaaham."),
    ("Formale: beravam.", "Per intero: beravam."),
    ("Formale: dastetun.", "Con rispetto: dastetun."),
    ("Formale: daarid... mikonid.", "Con shomaa: daarid... mikonid."),
    ("mehmun = ospite (colloquiale; formale mehmaan). daaram = ho.",
     "mehmun = ospite (a voce; per intero mehmaan). daaram = ho."),
    ("Formale: mehmaan. Colloquiale: mehmun. L'ospite resta sacro in entrambi.",
     "A voce mehmun, per intero mehmaan. L'ospite resta sacro."),
    ("mikhaam + congiuntivo bepazam. Formale: mikhaaham... bepazam.",
     "mikhaam + congiuntivo bepazam. Per intero: mikhaaham... bepazam."),
    ("Formale: mikhaaham. Colloquiale: mikhaam. Il congiuntivo dopo non cambia.",
     "A voce mikhaam, per intero mikhaaham. Il congiuntivo dopo non cambia."),
    ("Formale: shavam. Colloquiale: sham. Stesso congiuntivo, due registri.",
     "A voce sham, per intero shavam. Stesso congiuntivo."),
    ("baraat = per te (colloquiale).", "baraat = per te, tra amici."),
    ("Formale: baraaye shomaa. Tra amici: baraat.",
     "Con shomaa: baraaye shomaa. Tra amici: baraat."),
    ("Formale con shomaa: daarid... mikonid. Tra amici: daari... mikoni.",
     "Con shomaa: daarid... mikonid. Tra amici: daari... mikoni."),
    ("zud = presto/veloce; biya = vieni (imperativo colloquiale).",
     "zud = presto/veloce; biya = vieni, tra amici."),
    ("baa = con. miraam = vado (colloquiale; formale miravam).",
     "baa = con. miraam = vado (a voce; per intero miravam)."),
    ("No, sono nella famiglia (formale).", "No, sono nella famiglia (per intero)."),
    ("miri = vai (colloquiale). Formale: kojaa miravid?",
     "miri = vai, tra amici. Con shomaa: kojaa miravid?"),
    ("Formale: be + destinazione + miravam. Colloquiale: miraam + destinazione.",
     "Per intero: be + destinazione + miravam. A voce: miraam + destinazione."),
    ("è IL grazie a chi cucina, con -tun formale per Maman.",
     "è IL grazie a chi cucina, con -tun di rispetto per Maman."),
    ("Con -tun per persone più grandi o formali: Maman, ospiti, suoceri.",
     "Con -tun per persone più grandi: Maman, ospiti, suoceri."),
    ("Io sono in casa (formale).", "Io sono in casa (per intero)."),
    ("Corretta ma formale/scritta: dar khaane hastam suona da libro. Con gli amici si dice khune-am.",
     "Corretta ma da libro: dar khaane hastam. A voce si dice khune-am."),
    ("Che formale! Di' khune-am.", "Che paroloni! Di' khune-am."),
    ("E khaane è la forma formale di khune.", "E khaane è la parola piena di khune."),
    ("Colloquiale: khune (casa) + -am (sono). Formale: dar khaane hastam.",
     "A voce: khune (casa) + -am (sono). Per intero: dar khaane hastam."),
    ("Formale/scritto: khaane e hastam per intero. A voce, tra amici, khune-am.",
     "Khaane e hastam per intero. A voce, tra amici, khune-am."),
    ("Con shomaa (Lei/voi): sobhaane e khordid, più formale e gentile.",
     "Con shomaa (Lei/voi): sobhaane e khordid, più gentile."),
    ("ro dopo l'oggetto definito: khune ro. Nel formale diventa raa: khaane raa.",
     "ro dopo l'oggetto definito: khune ro. Per intero diventa raa: khaane raa."),
    ("Formale: khaane raa. Colloquiale: khune ro. Stessa frase, due registri.",
     "Per intero: khaane raa. A voce: khune ro. Stessa frase."),
    ("La domanda del tassista: kojaa = dove, mirid = andate (formale/plurale).",
     "La domanda del tassista: kojaa = dove, mirid = andate (con shomaa)."),
]


def clean_text(s):
    for old, new in REPLACEMENTS:
        s = s.replace(old, new)
    # fallback prudente: nessuna etichetta di registro deve restare a schermo
    s = re.sub(r"\s*\((?:colloquiale|formale|informale)\)", "", s, flags=re.I)
    s = re.sub(r"\b(?:colloquiale|formale|informale)\b", "parlato", s, flags=re.I)
    s = re.sub(r"\bdue registri\b", "due modi di dirlo", s, flags=re.I)
    s = re.sub(r"\bregistro\b", "modo di parlare", s, flags=re.I)
    return s


def is_register_quiz(q):
    if not isinstance(q, dict):
        return False
    prompt = q.get("consegna_it", "")
    why = q.get("spiegazione_it", "")
    return ("persona anziana o formale" in prompt
            or why.startswith("Tra amici va la forma")
            or why.startswith("Con rispetto va la forma"))


def walk(node):
    if isinstance(node, dict):
        node = {k: v for k, v in node.items() if k not in ("registro", "variante")}
        return {k: walk(v) for k, v in node.items()}
    if isinstance(node, list):
        return [walk(v) for v in node if not is_register_quiz(v)]
    if isinstance(node, str):
        return clean_text(node)
    return node


def main():
    path = ROOT / "data/seed.json"
    seed = json.loads(path.read_text(encoding="utf-8"))
    seed = walk(seed)
    seed["seedVersion"] = max(5, int(seed.get("seedVersion", 4)) if seed.get("seedVersion", 4) > 5 else 5)
    # dedupe frasi eventualmente identiche dopo la pulizia
    seen, phrases = set(), []
    for p in seed.get("phrases", []):
        key = (p.get("finglish", "").lower().strip(), p.get("italiano", "").lower().strip())
        if key in seen:
            continue
        seen.add(key)
        phrases.append(p)
    seed["phrases"] = phrases
    path.write_text(json.dumps(seed, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    pack = {"gz": base64.b64encode(
        gzip.compress(json.dumps(seed, ensure_ascii=False).encode("utf-8"))).decode()}
    (ROOT / "data/seed.pack.json").write_text(json.dumps(pack), encoding="utf-8")
    text = json.dumps(seed, ensure_ascii=False)
    print("seedVersion", seed["seedVersion"], "lessons", len(seed["lessons"]),
          "phrases", len(seed["phrases"]),
          "Reza", text.count("Reza"), "Francesco", text.count("Francesco"),
          "registro", text.lower().count("registro"),
          "colloquiale", text.lower().count("colloquiale"),
          "formale", text.lower().count("formale"))


if __name__ == "__main__":
    main()
