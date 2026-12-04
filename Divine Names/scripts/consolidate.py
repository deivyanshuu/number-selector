"""Join everything into one name inventory.

1. Indian names from Wiktionary / Wikidata are linked to their Sanskrit word: to a lemma of
   indic_lemmas.json when there is one, else a new lemma is made from the Monier-Williams entry
   (category "modern": Akash, Anurag, Mukti, Aarav ...). The link comes from the Wiktionary
   etymology when it names the Sanskrit word, else from the spelling (spell.spellings of the
   Sanskrit word gives the English spelling). Spelling links are marked "by spelling".
2. Names of other origins are merged by spelling and gender into one entry each.
3. Every name gets the counts of its spellings in the England & Wales and Ontario registers.

Output: work/inventory.json {"indic": [...lemmas...], "world": [...], "usage_unlinked": [...]}
"""
import json, os, re, sys, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spell import spellings
from mwfull import load as mw_load, slp_iast
from corpus import iast_to_slp1
from indic_lemmas import nominative, word_meaning
from segment import split

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
INDIC_LANG = {"Sanskrit", "Hindi", "Punjabi", "Bengali", "Tamil", "Telugu", "Malayalam", "Kannada", "Marathi",
              "Gujarati", "Pali", "Prakrit", "Hindustani", "India", "South Asia", "Odia", "Nepali", "Assamese", ""}


def low(s):
    return re.sub(r"[^a-z]", "", s.lower())


def main():
    L = json.load(open(os.path.join(ROOT, "work", "indic_lemmas.json"), encoding="utf-8"))
    EX = json.load(open(os.path.join(ROOT, "work", "expansions.json"), encoding="utf-8"))["forms"]
    W = json.load(open(os.path.join(ROOT, "work", "world_names_raw.json"), encoding="utf-8"))
    U = json.load(open(os.path.join(ROOT, "work", "usage.json"), encoding="utf-8"))
    mw = mw_load()

    targets = set(low(k) for k in U) | {low(s) for e in W for s in e["sp"]}
    by_iast = {}
    for i, x in enumerate(L):
        by_iast.setdefault(unicodedata.normalize("NFC", x["f"]), []).append(i)
    # spelling -> lemma ids (only spellings someone uses or a dictionary lists)
    sp2lem = collections.defaultdict(list)
    for i, x in enumerate(L):
        for sp in spellings(x["f"]):
            k = low(sp)
            if k in targets: sp2lem[k].append(i)
    print("lemma spellings matching targets:", len(sp2lem))

    def new_lemma(iast, g, why, meaning=""):
        slp = iast_to_slp1(iast)
        stem = slp
        # name form -> dictionary stem (ā-ending feminine stays; -ī of in-stems; -ā of an-stems)
        for cand in (slp, slp[:-1] + "in" if slp.endswith("I") else None, slp[:-1] + "an" if slp.endswith("A") else None,
                     slp[:-1] + "f" if slp.endswith("A") else None, slp + "a"):
            if cand and cand in mw: stem = cand; break
        key = unicodedata.normalize("NFC", iast)
        if key in by_iast:
            for j in by_iast[key]:
                if L[j]["g"] == g or g == "U": return j
        x = {"f": key, "s": stem, "g": "M" if g == "U" else g, "src": {"W": why}, "m": meaning or word_meaning(mw.get(stem, [])),
             "parts": split(stem) if stem in mw else [stem], "deity": [], "cat": ["modern"], "lit": [], "refs": [],
             "faith": "hindu", "names": []}
        L.append(x); by_iast.setdefault(key, []).append(len(L) - 1)
        for sp in spellings(key):
            k = low(sp)
            if k in targets: sp2lem[k].append(len(L) - 1)
        return len(L) - 1

    # popular modern names (modern.py)
    from modern import BOYS, GIRLS, NOTES
    for g, names in (("M", BOYS), ("F", GIRLS)):
        for nm in dict.fromkeys(names):
            iast, note = NOTES.get(nm, (None, ""))
            e = {"name": nm, "sp": [nm], "g": g, "lang": "", "comm": ["hindu"], "m": "", "src": ["Popular modern Indian names"],
                 "skt": iast or "", "native": "", "rom": "", "ety": "", "gloss": note}
            if iast == "":
                e["lang"] = "modern"; e["m"] = note
            W.append(e)
    import rev

    def indic_of(e):
        if e["src"][0].startswith("Sikh name parts"): return False       # Punjabi names stay Punjabi
        return e["lang"] in INDIC_LANG and ("hindu" in e["comm"] or "sikh" in e["comm"] or not e["comm"]) and "muslim" not in e["comm"]
    nonindic_sp = {low(s) for e in W if not indic_of(e) and not e["src"][0].startswith("Wikidata") for s in e["sp"]}

    # 1. link Indian names
    world, linked, unl, by_rev = [], 0, [], 0
    for e in W:
        if not indic_of(e):
            world.append(e); continue
        if e["src"][0].startswith("Wikidata") and low(e["name"]) in nonindic_sp:
            world.append(e); continue
        j = None
        if e["skt"]:
            j = new_lemma(e["skt"], e["g"], e["src"][0] + ": " + e["name"], "")
            how = "etymology"
        else:
            for s in e["sp"]:
                c = sp2lem.get(low(s))
                if c:
                    c = sorted(c, key=lambda i: (L[i]["g"] != e["g"] and e["g"] != "U",
                                                 -L[i]["src"].get("L", {}).get("lists", 0), -len(L[i]["cat"])))
                    j = c[0]; how = "by spelling"; break
        if j is None and e["sp"] and e["lang"] != "modern" and not e["src"][0].startswith("Wikidata")                 and "sikh" not in e["comm"]:
            r = rev.find(e["sp"][0])
            # a spelling match is only trusted when the word is a well-attested name word, or a Hindi compound
            r = [x for x in r if (x[1] == "word" and x[2] >= 4.5) or x[1].startswith("Hindi compound")
                 or (x[1].startswith("compound") and x[2] >= 4.0)]
            if r:
                slp, rhow, sc = r[0]
                g = e["g"]
                if g == "U":
                    u = U.get(e["sp"][0].lower())
                    g = ("F" if u["F"] > u["M"] else "M") if u and (u["F"] or u["M"]) else ("F" if slp[-1:] in "AIU" else "M")
                j = new_lemma(slp_iast(slp), g, e["src"][0] + ": " + e["name"], "")
                how = "by spelling: " + rhow
                by_rev += 1
        if j is None:
            if e["src"][0].startswith("Wikidata"): unl.append(e["name"]); continue
            world.append(e); continue
        x = L[j]
        x.setdefault("modern", {"sp": [], "src": [], "how": how, "wd": 0, "native": []})
        m = x["modern"]
        m["sp"] += [s for s in e["sp"] if s not in m["sp"]]
        if e["src"][0] not in m["src"]: m["src"].append(e["src"][0])
        if e.get("wd_count"): m["wd"] = max(m["wd"], e["wd_count"])
        if e.get("native"): m["native"].append(e["native"])
        if e.get("m") and not x["m"]: x["m"] = e["m"]
        if e["src"][0] == "Popular modern Indian names":
            m["popular"] = True
            if e.get("gloss"): m["note"] = e["gloss"]
        if e["comm"] and "sikh" in e["comm"]: x.setdefault("comm", []).append("sikh")
        linked += 1
    print("linked Indian names:", linked, "(", by_rev, "through rev.find ); unlinked Wikidata names:", len(unl))

    # 2. merge world names by (spelling, gender)
    M = {}
    for e in world:
        if not e["sp"]: continue
        key = (low(e["sp"][0]), e["g"] if e["g"] != "U" else "U")
        if key not in M and e["g"] == "U":
            for gg in ("M", "F"):
                if (low(e["sp"][0]), gg) in M: key = (low(e["sp"][0]), gg); break
        if key in M:
            t = M[key]
            t["sp"] += [s for s in e["sp"] if s not in t["sp"]]
            t["src"] += [s for s in e["src"] if s not in t["src"]]
            t["comm"] += [c for c in e["comm"] if c not in t["comm"]]
            if not t["m"] and e["m"]: t["m"] = e["m"]
            if not t.get("fig") and e.get("fig"): t["fig"] = e["fig"]
            if e.get("gloss") and e["gloss"] not in t.get("glosses", []): t.setdefault("glosses", []).append(e["gloss"])
            if e.get("verses"): t["verses"] = max(t.get("verses", 0), e["verses"])
            if e.get("wd_count"): t["wd_count"] = max(t.get("wd_count", 0), e["wd_count"])
        else:
            t = dict(e); t["glosses"] = [e["gloss"]] if e.get("gloss") else []
            M[key] = t
    world = list(M.values())

    # 3. usage
    def usage_of(sps):
        tot = {"M": 0, "F": 0, "recent": 0, "used": []}
        for s in sps:
            u = U.get(s.lower())
            if u:
                tot["M"] += u["M"]; tot["F"] += u["F"]; tot["recent"] += u["recent"]; tot["used"].append(s)
        return tot
    for x in L:
        sps = list(spellings(x["f"])) + x.get("modern", {}).get("sp", [])
        x["usage"] = usage_of(dict.fromkeys(sps))
    for e in world:
        e["usage"] = usage_of(e["sp"])
    json.dump({"indic": L, "world": world, "wikidata_unlinked": unl}, open(os.path.join(ROOT, "work", "inventory.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    print(len(L), "Indic lemmas (", sum(1 for x in L if "modern" in x["cat"]), "new modern );", len(world), "world names")
    print("Indic used abroad:", sum(1 for x in L if x["usage"]["used"]), "; world used abroad:", sum(1 for e in world if e["usage"]["used"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
