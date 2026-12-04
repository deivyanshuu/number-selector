"""Meanings and the language of origin of world names, read from the Wiktionary etymologies.

For each given name: every Wiktionary entry (English, Arabic, Hebrew, Persian, Urdu ...) that has an
etymology. The meaning is taken only from explicit glosses: 'literally “shining glory”', 'lit. ‘to wean’',
'meaning “gift”', or the gloss of the source word in the last 'from <language> <word> (“gloss”)'.
The origin is the oldest language of the chain: the first language of an 'Etymology tree', else the last
'from <language>' of the prose.

Output: work/world_meanings.json {lowercase name: {"m": meaning, "origin": key, "ety_lang": language}}
"""
import json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")

LANG_ORIGIN = [
    (r"Biblical Hebrew|Hebrew|Phoenician|Canaanite", "hebrew"),
    (r"Aramaic|Jewish Babylonian Aramaic", "aramaic"),
    (r"Classical Syriac|Syriac", "syriac"),
    (r"Arabic|Old South Arabian", "arabic"),
    (r"Avestan|Old Persian|Middle Persian|Parthian", "avestan"),
    (r"Classical Persian|Persian|Dari", "persian"),
    (r"Ottoman Turkish|Turkish|Old Turkic|Mongolian|Proto-Turkic", "turkish"),
    (r"Sanskrit|Prakrit|Pali|Hindustani|Hindi|Punjabi|Bengali|Tamil|Telugu|Malayalam|Kannada|Gujarati|Marathi", "sanskrit"),
    (r"Ancient Greek|Koine Greek|Byzantine Greek|Greek", "greek"),
    (r"Latin|Late Latin|Medieval Latin|Old Latin|Etruscan", "latin"),
    (r"Proto-Germanic|Proto-West Germanic|Old English|Middle English|Old High German|Old Norse|Frankish|Gothic|Old Saxon|Old Frisian|Anglo-Norman", "germanic"),
    (r"Proto-Celtic|Old Irish|Middle Irish|Irish|Welsh|Old Welsh|Scottish Gaelic|Cornish|Breton|Gaulish", "celtic"),
    (r"Old French|Middle French|French|Italian|Spanish|Portuguese|Occitan|Catalan", "european"),
    (r"Old Church Slavonic|Proto-Slavic|Russian|Polish|Czech|Serbo-Croatian", "european"),
    (r"Coptic|Egyptian|Demotic", "coptic"),
    (r"Yiddish", "yiddish"),
    (r"English", "english"),
]
LANG_RX = re.compile(r"\b(" + "|".join(p for p, _ in LANG_ORIGIN) + r")\b")


def origin_of(lang):
    for p, k in LANG_ORIGIN:
        if re.fullmatch(p, lang): return k
    return None


GLOSS = [
    re.compile(r"\blit(?:erally|\.)\s*(?:means?\s*)?[“‘'\"]([^”’'\"]{2,60})[”’'\"]"),
    re.compile(r"\bmeaning\s+[“‘'\"]([^”’'\"]{2,60})[”’'\"]"),
    re.compile(r"\bmeans\s+[“‘'\"]([^”’'\"]{2,60})[”’'\"]"),
]
SRC_GLOSS = re.compile(r"\(([^()]*?)[“]([^”]{2,60})[”]\)")


def ety_meaning(ety):
    for rx in GLOSS:
        m = rx.search(ety)
        if m: return m.group(1).strip()
    prose = ety.split("\n")[-1] if ety.startswith("Etymology tree") else ety
    # the glosses of the words named in the prose: 'from עֲזַרְיָה (ʿăzaryā, “helped by God”)'
    gl = [g for _, g in SRC_GLOSS.findall(prose)]
    gl = [g for g in gl if not re.search(r"\b(name|given name|surname|son of|male|female)\b", g)]
    if gl:
        # compounds: 'from X (“a”) + Y (“b”)'
        if " + " in prose and len(gl) >= 2:
            return " + ".join(gl[:3])
        return gl[0]
    return ""


def ety_origin(ety):
    if not ety: return None, None
    if ety.startswith("Etymology tree"):
        tree = ety.split("\n")[1:]
        for line in tree:
            m = LANG_RX.match(line.strip())
            if m: return origin_of(m.group(1)), m.group(1)
        return None, None
    hits = re.findall(r"\b(?:from|of|via)\s+(?:the\s+)?(" + LANG_RX.pattern[3:-3] + r")\b", ety)
    if hits:
        return origin_of(hits[-1]), hits[-1]
    m = LANG_RX.search(ety)
    return (origin_of(m.group(1)), m.group(1)) if m else (None, None)


def main():
    out = {}
    for fn in sorted(glob.glob(os.path.join(ROOT, "sources", "wiktionary", "*.jsonl"))):
        for line in open(fn, encoding="utf-8"):
            try: d = json.loads(line)
            except Exception: continue
            w = d.get("word") or ""
            ety = d.get("etymology_text") or ""
            if not w or not ety: continue
            senses = " ".join(g for s in d.get("senses", []) for g in s.get("glosses", []))
            if not re.search(r"given name|male name|female name|unisex name", senses): continue
            k = w.lower()
            names = [k]
            # romanised forms of non-Latin entries
            for f in d.get("forms", []):
                if "romanization" in f.get("tags", []): names.append(f["form"].lower())
            m = ety_meaning(ety)
            o, ol = ety_origin(ety)
            for k in names:
                r = out.setdefault(k, {"m": "", "origin": None, "ety_lang": None, "n": 0})
                if m and not r["m"]: r["m"] = m
                # an English entry's etymology names the real origin; prefer the oldest seen
                if o and (r["origin"] is None or d.get("lang") == "English"): r["origin"], r["ety_lang"] = o, ol
                r["n"] += 1
    json.dump(out, open(os.path.join(ROOT, "work", "world_meanings.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(len(out), "names;", sum(1 for v in out.values() if v["m"]), "with a meaning;",
          collections.Counter(v["origin"] for v in out.values()).most_common())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
