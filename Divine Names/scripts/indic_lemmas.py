"""Indic name lemmas (one per name form and gender) from:
  L   the 60 sacred name lists (divine_names_master.csv, built earlier)
  MW  Monier-Williams proper names: epithets of gods, people of the epics and Purāṇas, celestial
      beings, rivers, mountains, stars, rāgas (mwnames.classify)
Each lemma is split into its members (segment.split). Output: work/indic_lemmas.json

A lemma: {"f": IAST name form, "s": SLP1 stem, "g": "M"/"F", "src": {...}, "m": meaning,
          "parts": [SLP1 members], "deity": [...], "cat": [...], "lit": [...], "faith": "hindu|buddhist|jain"}
"""
import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mwfull import load as mw_load, slp_iast
from mwnames import classify
from segment import split
from amara import deva_to_slp1

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "work", "indic_lemmas.json")

BUDDHIST = {"Buddha", "Bodhisattva", "Tathāgata", "Pratyeka-buddha", "Buddhist", "Buddh", "Arhat", "Śākya-muni"}
JAIN = {"Jina", "Jaina", "Jain", "Arhat", "Tīrthaṃkara", "Tīrtha-kara", "Mahā-vīra", "Ṛṣabha", "Pārśva"}


def nominative(stem, g):
    """Name form (nominative singular without visarga) of an SLP1 stem."""
    s = stem
    if g == "M":
        if s.endswith("han"): return s[:-3] + "hA"
        if s.endswith("in") and len(s) > 3: return s[:-2] + "I"
        if s.endswith("an") and len(s) > 3: return s[:-2] + "A"
        if s.endswith(("mat", "vat")) and len(s) > 4: return s[:-3] + s[-3] + "An"
        if s.endswith("f"): return s[:-1] + "A"
    else:
        if s.endswith("an") and len(s) > 3: return s[:-2] + "A"
        if s.endswith("f"): return s[:-1] + "A"
    if s.endswith("c") or s.endswith("j"): return s[:-1] + "k"
    return s


def word_meaning(senses):
    for s in senses:
        if s["name"]: continue
        g = re.sub(r"^(?:(?:m|f|n|mfn|mf|ind|du|pl|cf|a)\.\s*)+", "", s["g"]).strip(" ,;")
        g = re.sub(r"\s*\(\s*\)|;\s*;", "", g)
        if len(g) > 2 and not g.startswith(("See", "= ", "id.", "v.l.")):
            return g[:160]
    return ""


def main():
    mw = mw_load()
    lem = {}

    def get(slp, g):
        key = (slp, g)
        if key not in lem:
            f = slp_iast(nominative(slp, g))
            lem[key] = {"f": f, "s": slp, "g": g, "src": {}, "m": "", "parts": None, "deity": [], "cat": [],
                        "lit": [], "refs": [], "faith": "hindu", "names": []}
        return lem[key]

    # L: the sacred lists
    rows = list(csv.DictReader(open(os.path.join(ROOT, "divine_names_master.csv"), encoding="utf-8-sig")))
    for r in rows:
        if r["Single-word name"] == "phrase (not a single name)":
            continue
        stem = deva_to_slp1(r["Stem"]) if r["Stem"] else deva_to_slp1(r["Devanagari"])
        x = get(stem, r["Gender"])
        x["f"] = r["IAST"]
        x["src"]["L"] = {"lists": int(r["No. of lists"] or 0), "status": r["Status"], "found": r["Found in (list #number)"][:300]}
        x["deity"] += [d.strip() for d in r["Deities"].split(",") if d.strip()]
        x["m"] = x["m"] or r["Meaning (Monier-Williams / Apte)"]
        x["cat"].append("list-name")

    # MW: proper names
    for k1, senses in mw.items():
        hits = []
        for s in senses:
            if not s["name"]:
                continue
            c, t = classify(s["g"], s["refs"])
            if c in ("epithet", "person", "person_f", "being", "nature", "music"):
                hits.append((c, t, s))
        if not hits:
            continue
        for c, t, s in hits:
            lex = s["lex"]
            if c == "person_f" or lex.startswith("f"):
                g = "F"
            elif lex.startswith("n") and c not in ("epithet",):
                continue
            else:
                g = "M"
            if c == "epithet" and t in ("Durgā", "Lakṣmī", "Sarasvatī", "Pārvatī", "Umā", "Sītā", "Gaṅgā", "Ganges",
                                         "Rādhā", "Aditi", "Rati", "Śacī", "Indrāṇī", "Gāyatrī", "Sāvitrī", "Lalitā",
                                         "Kālī", "Cāmuṇḍā", "Caṇḍikā", "Caṇḍī", "Bhavānī", "Annapūrṇā", "Tārā",
                                         "Gaurī", "Devī", "Svāhā", "Svadhā", "Uṣas", "Lakṣmi", "Durgā or Pārvatī",
                                         "Pārvatī or Durgā", "Devakī", "Yaśodā", "Draupadī", "Kuntī", "Rukmiṇī"):
                g = "F" if not lex.startswith("m") else g
            if lex.startswith("n") and g == "M" and c == "epithet":
                g = "M"
            x = get(k1, g)
            x["src"].setdefault("MW", {"senses": 0})
            x["src"]["MW"]["senses"] += 1
            x["cat"].append(c if c != "person_f" else "person")
            if c == "epithet":
                x["deity"].append(t)
            x["refs"] += s["refs"][:6]
            x["lit"] += [l.split()[0].strip(",;") for l in s["lit"] if l.strip()][:6]
            x["names"].append(s["g"][:220])
            if set(s["refs"]) & BUDDHIST or t in BUDDHIST: x["faith"] = "buddhist"
            if set(s["refs"]) & JAIN or t in JAIN: x["faith"] = "jain"
        for key in [(k1, "M"), (k1, "F")]:
            if key in lem and not lem[key]["m"]:
                lem[key]["m"] = word_meaning(senses)

    # dictionary meaning for list names too, and the compound split
    n = 0
    for (slp, g), x in lem.items():
        if not x["m"] and slp in mw:
            x["m"] = word_meaning(mw[slp])
        x["parts"] = split(slp)
        x["deity"] = sorted(set(x["deity"]))
        x["cat"] = sorted(set(x["cat"]))
        x["refs"] = sorted(set(x["refs"]))[:12]
        x["lit"] = sorted(set(x["lit"]))[:12]
        x["names"] = x["names"][:6]
        n += 1
    out = [dict(x) for x in lem.values()]
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print(len(out), "lemmas;", sum(1 for x in out if "L" in x["src"]), "from lists;", sum(1 for x in out if "MW" in x["src"]),
          "from MW names;", sum(1 for x in out if "L" in x["src"] and "MW" in x["src"]), "both;",
          sum(1 for x in out if x["parts"] and len(x["parts"]) > 1), "compounds;", sum(1 for x in out if not x["parts"]), "unsplit unknown")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
