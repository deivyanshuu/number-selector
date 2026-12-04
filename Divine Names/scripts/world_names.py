"""Given names beyond the Sanskrit name lists: modern Indian names and the names of Muslim, Christian,
Sikh, Jewish and Parsi families, from:

  Wiktionary (kaikki.org extracts, CC BY-SA): given-name entries in Hindi, Bengali, Marathi, Gujarati,
      Tamil, Telugu, Kannada, Malayalam, Odia, Nepali, Assamese, Punjabi, Urdu, Arabic, Persian, Hebrew
      and Sanskrit, and English entries for given names of Hebrew, Aramaic, Greek, Latin, Arabic, Persian,
      Sanskrit, Hindi and Punjabi origin. Spellings, gender, origin and the meaning of the root.
  Wikidata: given names of people with Indian citizenship (3,930 names with counts).
  Theographic Bible data (CC BY-SA): the people of the Bible, with Easton's Bible Dictionary text.
  Wikipedia: the 99 Names of God in Islam (for the Abdul- names).
  ONS / Ontario counts (usage.py): which spellings parents in England, Wales and Ontario use.
Indian names whose source is a Sanskrit word are linked to the Sanskrit lemma (indic_lemmas.json)
or to the Monier-Williams word they come from.

Output work/world_names.json: list of
  {"name", "sp": [spellings], "g": "M"|"F"|"U", "lang": origin language, "comm": [communities],
   "m": meaning, "src": [sources], "skt": IAST source word or "", "lemma": index into indic_lemmas or -1,
   "fig": figure key or "", "native": native-script form, "rom": romanization, "ety": etymology (short)}
"""
import csv, json, os, re, sys, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spell import spellings, standard

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SRC = os.path.join(ROOT, "sources")
WK = os.path.join(SRC, "wiktionary")

LANG_COMM = {"Arabic": ["muslim"], "Urdu": ["muslim"], "Persian": ["muslim"], "Hebrew": ["jewish"],
             "Punjabi": ["sikh"], "Hindi": ["hindu"], "Bengali": ["hindu"], "Marathi": ["hindu"],
             "Gujarati": ["hindu"], "Tamil": ["hindu"], "Telugu": ["hindu"], "Kannada": ["hindu"],
             "Malayalam": ["hindu"], "Odia": ["hindu"], "Nepali": ["hindu"], "Assamese": ["hindu"],
             "Sanskrit": ["hindu"]}
ORIGINS = ["Biblical Hebrew", "Hebrew", "Aramaic", "Koine Greek", "Ancient Greek", "Greek", "Latin", "Arabic",
           "Classical Persian", "Old Persian", "Middle Persian", "Avestan", "Persian", "Sanskrit", "Hindi",
           "Punjabi", "Urdu", "Turkish", "Yiddish", "Bengali", "Tamil", "Telugu", "Malayalam", "Kannada",
           "Marathi", "Gujarati", "Pali", "Prakrit", "Hindustani", "Syriac", "Classical Syriac"]
KEEP_EN = {"Hebrew", "Biblical Hebrew", "Aramaic", "Koine Greek", "Ancient Greek", "Greek", "Latin", "Arabic",
           "Persian", "Classical Persian", "Old Persian", "Middle Persian", "Avestan", "Sanskrit", "Hindi",
           "Punjabi", "Urdu", "Turkish", "Yiddish", "Bengali", "Tamil", "Telugu", "Malayalam", "Kannada",
           "Marathi", "Gujarati", "Pali", "Hindustani", "Syriac", "Classical Syriac", "India", "South Asia"}
INDIC = {"Sanskrit", "Hindi", "Punjabi", "Bengali", "Tamil", "Telugu", "Malayalam", "Kannada", "Marathi",
         "Gujarati", "Pali", "Prakrit", "Hindustani", "India", "South Asia", "Odia", "Nepali", "Assamese"}


def gender_of(gl):
    gl = gl.lower()
    m = "male given name" in gl and "female given name" not in gl.replace("male or female", "")
    f = "female given name" in gl
    if "unisex" in gl or "male or female" in gl or (m and f) or ("male given name" in gl.replace("female given name", "") and f):
        return "U"
    return "F" if f else ("M" if "male given name" in gl else "U")


def meaning_of(ety):
    """The gloss of the root word: literally “...”, else the first “...” in the etymology."""
    if not ety: return ""
    m = re.search(r"literally\s+[“\"]([^”\"]{2,80})[”\"]", ety)
    if m: return m.group(1)
    m = re.search(r"[“]([^”]{2,80})[”]", ety)
    return m.group(1) if m else ""


def origin_of(ety, gl):
    m = re.search(r"given name from ([A-Z][a-z]+(?: [A-Z][a-z]+)?)", gl)
    found = []
    for o in ORIGINS:
        for mm in re.finditer(r"\b" + o + r"\b", ety or ""):
            found.append((mm.start(), o))
    found.sort()
    deep = found[-1][1] if found else ""
    first = m.group(1) if m else ""
    return first, deep


def skt_source(ety):
    m = re.search(r"Sanskrit [^\s(]+ \(([^,)“]+)", ety or "")
    return unicodedata.normalize("NFC", m.group(1).strip()) if m else ""


def spell_list(gl, word):
    """English spellings given in the gloss: 'a male given name, Hasan and Hassan' -> [Hasan, Hassan]."""
    out = []
    for m in re.finditer(r"given name(?: from [A-Za-z ]+?)?,\s*([^|]+)", gl):
        t = m.group(1)
        t = re.split(r",?\s*(?:feminine|masculine) equivalent|,?\s*equivalent to|,?\s*from |,?\s*used |;|\(", t)[0]
        for p in re.split(r",\s*|\s+and\s+|\s+or\s+", t):
            p = p.strip(" .")
            if re.fullmatch(r"[A-Z][A-Za-z'\-]{1,30}", p): out.append(p)
    if word and re.fullmatch(r"[A-Z][a-z'\-]+", word): out.insert(0, word)
    vf = re.search(r"variant forms? ([^|.]+)", gl)
    if vf:
        for p in re.split(r",\s*|\s+and\s+|\s+or\s+", vf.group(1)):
            p = p.strip(" .")
            if re.fullmatch(r"[A-Z][A-Za-z'\-]{1,30}", p): out.append(p)
    seen, res = set(), []
    for p in out:
        if p.lower() not in seen: seen.add(p.lower()); res.append(p)
    return res


def ascii_rom(r, lang):
    """Plain English spelling of a Wiktionary romanization (ḥasan -> Hasan, ākāś -> Akash)."""
    r = r.strip().split(",")[0].split(" ")[0]
    indic = lang in INDIC or "hindu" in LANG_COMM.get(lang, [])
    rep = [("ś", "sh"), ("ṣ", "sh"), ("š", "sh"), ("č", "ch"), ("ṅ", "n"), ("ñ", "n"), ("ṛ", "ri"), ("ḵ", "kh"),
           ("ġ", "gh"), ("ẖ", "kh"), ("ṯ", "th"), ("ḏ", "dh"), ("ʕ", ""), ("ʔ", ""), ("ʿ", ""), ("ʾ", ""),
           ("'", ""), ("ʻ", ""), ("ʼ", "")]
    if indic:
        r = r.replace("ch", "chh").replace("c", "ch").replace("chhh", "chh")
    for a, b in rep:
        r = r.replace(a, b)
    r = unicodedata.normalize("NFD", r)
    r = "".join(c for c in r if unicodedata.category(c) != "Mn")
    r = re.sub(r"[^A-Za-z\-]", "", r)
    return r[:1].upper() + r[1:] if len(r) > 1 else ""


def wiktionary():
    ents = []
    for fn in sorted(os.listdir(WK)):
        if not fn.endswith("_names.jsonl") or fn.startswith("en_"): continue
        lang = fn.split("_")[0]
        for line in open(os.path.join(WK, fn), encoding="utf-8"):
            d = json.loads(line)
            gl = " | ".join(g for s in d.get("senses", []) for g in s.get("glosses", []))
            if "given name" not in gl: continue
            ety = d.get("etymology_text", "") or ""
            rom = [f["form"] for f in d.get("forms", []) if "romanization" in f.get("tags", [])]
            first, deep = origin_of(ety, gl)
            o = deep or first or lang
            comm = list(LANG_COMM.get(lang, []))
            if o in ("Arabic", "Classical Persian", "Persian", "Urdu", "Turkish") and lang not in ("Hebrew",):
                comm = ["muslim"]
            if lang == "Punjabi" and o not in ("Arabic", "Persian", "Classical Persian"):
                comm = ["sikh", "hindu"]
            if lang == "Persian" and re.search(r"Avestan|Old Persian|Middle Persian|Zoroastr|Shahnameh", ety + gl):
                comm = ["muslim", "parsi"]
            sp = spell_list(gl, "")
            if not sp and skt_source(ety) and lang not in ("Arabic", "Urdu", "Persian", "Hebrew"):
                sp = [standard(skt_source(ety))]
            if not sp and rom:
                a = ascii_rom(rom[0], lang)
                if a: sp = [a]
            ents.append({"name": sp[0] if sp else "", "sp": sp, "g": gender_of(gl), "lang": o, "comm": comm,
                         "m": meaning_of(ety), "src": ["Wiktionary (%s)" % lang], "skt": skt_source(ety),
                         "native": d.get("word", ""), "rom": rom[0] if rom else "", "ety": ety[:300],
                         "gloss": gl[:300]})
    # English Wiktionary
    for line in open(os.path.join(WK, "en_names.jsonl"), encoding="utf-8"):
        if "given name" not in line: continue
        d = json.loads(line)
        if d.get("lang") != "English": continue
        gl = " | ".join(g for s in d.get("senses", []) for g in s.get("glosses", []))
        if "given name" not in gl: continue
        ety = d.get("etymology_text", "") or ""
        first, deep = origin_of(ety, gl)
        o = first if first in KEEP_EN else (deep if deep in KEEP_EN else "")
        if not o: continue
        word = d.get("word", "")
        comm = []
        if o in ("Arabic", "Urdu", "Turkish") or "Muslim" in gl: comm = ["muslim"]
        elif o in ("Persian", "Classical Persian", "Old Persian", "Middle Persian", "Avestan"): comm = ["parsi", "muslim"]
        elif o in ("Hebrew", "Biblical Hebrew", "Aramaic", "Yiddish"): comm = ["jewish", "christian"]
        elif o in ("Koine Greek", "Ancient Greek", "Greek", "Latin", "Syriac", "Classical Syriac"): comm = ["christian"]
        elif o == "Punjabi" or "Sikh" in gl: comm = ["sikh"]
        elif o in INDIC: comm = ["hindu"]
        if "Sikh" in gl and "sikh" not in comm: comm.append("sikh")
        sp = spell_list(gl, word)
        ents.append({"name": word, "sp": sp, "g": gender_of(gl), "lang": o, "comm": comm, "m": meaning_of(ety),
                     "src": ["Wiktionary (English)"], "skt": skt_source(ety), "native": "", "rom": "",
                     "ety": ety[:300], "gloss": gl[:300]})
    return ents


def bible():
    P = json.load(open(os.path.join(SRC, "bible", "people.json"), encoding="utf-8"))
    out = []
    for p in P:
        f = p["fields"]
        nm = f.get("name", "")
        if not nm or not f.get("isProperName", True): continue
        txt = re.sub(r"\s+", " ", f.get("dictionaryText", "") or "")
        m = re.search(r"(?:name )?(?:means?|meaning|signif(?:ies|ying)|i\.e\.,)\s+[\"“]?([^.;\"”(]{3,80})", txt)
        g = {"Male": "M", "Female": "F"}.get(f.get("gender", ""), "U")
        out.append({"name": nm, "sp": [nm], "g": g, "lang": "Biblical", "comm": ["christian", "jewish"],
                    "m": m.group(1).strip(" ,") if m else "", "src": ["Bible (Theographic / Easton)"], "skt": "",
                    "native": "", "rom": "", "ety": "", "gloss": txt[:600], "fig": "bible:" + f.get("slug", nm),
                    "verses": len(f.get("verses", []) or []), "bslug": f.get("slug", "")})
    return out


def islam_99():
    t = open(os.path.join(SRC, "wikipedia", "Names_of_God_in_Islam.wiki"), encoding="utf-8").read()
    t = t.split("=== al-Tirmidhi's list ===")[1].split("\n|}")[0]
    rows = t.split("\n|-")
    out = []
    for r in rows:
        r = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", r, flags=re.S)
        cells = [c.strip() for c in r.replace("\n|", "||").split("||")]
        cells = [c for c in cells if c and c != "-"]
        k = next((i for i, c in enumerate(cells) if "{{huge" in c), None)
        if k is None or k + 2 >= len(cells): continue
        link = r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]"
        rom = re.sub(link, r"\1", cells[k + 1]).strip(" '")
        tr = re.sub(link, r"\1", cells[k + 2]).strip(" ./")
        if "-" in rom and not rom.startswith("{"):
            out.append((rom, tr))
    return out


def abdul_names(names99):
    """Abdul-X: 'servant of the X'. Spellings follow common South Asian / UK usage."""
    out, seen = [], {}
    for rom, tr in names99:
        art, _, base = rom.partition("-")
        if " " in base or "-" in base: continue          # Mālik al-Mulk, Dhū l-Jalāli wa-l-Ikrām
        b = base.replace("ʿ", "").replace("ʾ", "").replace("'", "")
        for a, c in (("ṯ", "th"), ("ḏ", "dh"), ("ḫ", "kh"), ("ġ", "gh"), ("š", "sh")):
            b = b.replace(a, c)
        b = unicodedata.normalize("NFD", b)
        b = "".join(c for c in b if unicodedata.category(c) != "Mn")
        b = re.sub(r"iyy$", "i", b); b = re.sub(r"uww$", "u", b); b = re.sub(r"rr$", "r", b)
        b = b[:1].upper() + b[1:]
        tr = re.sub(r"^\|\s*", "", tr)
        tr = "; ".join(re.sub(r"^The\s+", "", p.strip()) for p in re.split(r",\s*(?=The\b)|/", tr) if p.strip())
        if b in seen:
            seen[b]["m"] += "; " + tr; continue
        if b.lower() in ("lah",): continue
        sun = art.lower()[-1:] if art.lower() not in ("al",) else "l"
        joined = "Abdul" + ("" if sun == "l" else "") + b
        forms = ["Abdul " + b, "Abdul" + b.lower(), "Abd al-" + b, "Abdur " + b if sun == "r" else "",
                 "Abdus " + b if sun == "s" else "", "Abdul-" + b]
        forms = [f for f in forms if f]
        e = {"name": "Abdul " + b, "sp": forms, "g": "M", "lang": "Arabic", "comm": ["muslim"],
             "m": "servant of God, the " + tr, "src": ["99 Names of God (Wikipedia)"],
             "skt": "", "native": "", "rom": "ʿAbd " + rom, "ety": "", "gloss": "", "fig": "allah:" + b.lower()}
        seen[b] = e
        out.append(e)
        out.append({"name": b, "sp": [b], "g": "M", "lang": "Arabic", "comm": ["muslim"],
                    "m": tr, "src": ["99 Names of God (Wikipedia)"], "skt": "", "native": "",
                    "rom": rom, "ety": "", "gloss": "one of the 99 Names of God; as a person's name usually with Abdul-",
                    "fig": "allah:" + b.lower(), "only_with_abdul": True})
    return out


SIKH_PRE = {"Gur": "the Guru", "Har": "God (Hari)", "Jas": "glory, praise", "Man": "mind, heart", "Bal": "strength",
            "Kul": "family, lineage", "Sukh": "peace, happiness", "Param": "supreme", "Raj": "kingdom, rule",
            "Amar": "immortal", "Nav": "new", "Prabh": "God, the Lord", "Jot": "divine light", "Dal": "army",
            "Kar": "doer, deed", "Ran": "battle", "Dil": "heart", "Sim": "remembrance", "Har": "God",
            "Inder": "Indra, lord", "Sat": "truth", "Jag": "world", "Arsh": "heaven", "Akal": "the Timeless One",
            "Gagan": "sky", "Kiran": "ray of light", "Daman": "control", "Ekam": "the One", "Noor": "light",
            "Mehar": "grace", "Rab": "God", "Japji": "meditation", "Taran": "salvation", "Anmol": "priceless",
            "Avtar": "incarnation", "Hardev": "God", "Tej": "radiance", "Sohan": "beautiful", "Moh": "love",
            "Bhag": "fortune", "Dev": "divine", "Kirat": "honest work", "Har": "God", "Ishar": "God", "Pal": "protector",
            "Amrit": "nectar", "Charan": "feet (of the Guru)", "Ravi": "sun", "Sur": "melody", "Ek": "one", "Rup": "form",
            "Prem": "love", "Gun": "virtue", "Jai": "victory", "Bir": "brave", "Raman": "joy", "Parv": "festival",
            "Hira": "diamond", "Lakh": "lakh, countless", "Manjot": "", "Sahib": "lord"}
SIKH_SUF = {"preet": "love", "deep": "lamp, light", "jeet": "victory", "jit": "victory", "inder": "Indra, lord",
            "winder": "lord", "want": "endowed with", "meet": "friend", "leen": "absorbed in", "jot": "light",
            "noor": "light", "kirat": "praise", "bir": "brave", "veer": "brave", "pal": "protector", "dev": "divine",
            "simran": "remembrance", "mehar": "grace", "sharan": "refuge", "charan": "feet", "pinder": "body, being",
            "bhajan": "devotion", "ween": "", "raj": "kingdom", "man": "mind", "vir": "brave", "nam": "name (Naam)",
            "naam": "the Name (Naam)", "noorr": "", "sukh": "peace", "joy": "", "tej": "radiance", "jas": "glory",
            "rattan": "jewel", "ratan": "jewel", "dass": "servant", "das": "servant", "pyara": "beloved",
            "pyari": "beloved", "kaur": "", "ishwar": "God", "karan": "", "bans": "lineage"}


def sikh_names(usage, known):
    """Sikh compound names (prefix + suffix), kept if parents abroad use them or a dictionary lists them."""
    out = []
    pre = {k: v for k, v in SIKH_PRE.items() if v}
    suf = {k: v for k, v in SIKH_SUF.items() if v}
    for p, pm in pre.items():
        for s, sm in suf.items():
            nm = p + s
            if nm.lower().startswith(p.lower() + p.lower()): continue
            u = usage.get(nm.lower())
            if not u and nm.lower() not in known: continue
            g = "U" if u and u["M"] and u["F"] and min(u["M"], u["F"]) > 0.15 * max(u["M"], u["F"]) else \
                ("F" if u and u["F"] > u["M"] else "M")
            out.append({"name": nm, "sp": [nm], "g": g, "lang": "Punjabi", "comm": ["sikh"],
                        "m": "%s + %s" % (pm, sm), "src": ["Sikh name parts; used in UK/Canada registers"] if u else ["Sikh name parts"],
                        "skt": "", "native": "", "rom": "", "ety": "", "gloss": ""})
    return out


def main():
    usage = json.load(open(os.path.join(ROOT, "work", "usage.json"), encoding="utf-8"))
    W = wiktionary()
    B = bible()
    n99 = islam_99()
    A = abdul_names(n99)
    known = {s.lower() for e in W for s in e["sp"]}
    S = sikh_names(usage, known)
    # Wikidata: given names of Indian people
    wd = []
    for r in csv.DictReader(open(os.path.join(SRC, "wikidata", "india_gn_counts.csv"), encoding="utf-8")):
        nm = r["en"].strip()
        if re.fullmatch(r"[A-Z][a-z]+", nm or ""):
            wd.append({"name": nm, "sp": [nm], "g": "U", "lang": "", "comm": [], "m": "", "src": ["Wikidata (Indian people)"],
                       "skt": "", "native": "", "rom": "", "ety": "", "gloss": "", "wd_count": int(r["c"])})
    allx = W + B + A + S + wd
    json.dump(allx, open(os.path.join(ROOT, "work", "world_names_raw.json"), "w", encoding="utf-8"), ensure_ascii=False)
    c = collections.Counter()
    for e in allx:
        for k in e["comm"] or ["?"]: c[k] += 1
    print(len(W), "Wiktionary;", len(B), "Bible;", len(n99), "names of God ->", len(A), ";", len(S), "Sikh;", len(wd), "Wikidata")
    print(c)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
