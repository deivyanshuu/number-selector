"""Convert every extracted name to stem / name form, and verify it against independent sources.
Writes work/analyzed.json."""
import json, os, re, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sanskrit import deva_to_iast, iast_to_english, short_form, clean
from stem import cands_dative, is_dative, strip_nom, join_split_compound
import dictionaries

SRC = os.path.join(HERE, "..", "sources"); WORK = os.path.join(HERE, "..", "work")
D = dictionaries.load()

# ---------------------------------------------------------------- dictionary helpers
NASAL = {"क": "ङ", "ख": "ङ", "ग": "ङ", "घ": "ङ", "च": "ञ", "छ": "ञ", "ज": "ञ", "झ": "ञ", "ट": "ण", "ठ": "ण",
         "ड": "ण", "ढ": "ण", "त": "न", "थ": "न", "द": "न", "ध": "न", "न": "न", "प": "म", "फ": "म", "ब": "म",
         "भ": "म", "म": "म"}
def nasal_forms(w):
    """anusvara ↔ class nasal spellings (शंकर / शङ्कर)"""
    a = re.sub("ं(.)", lambda m: (NASAL[m.group(1)] + "\u094d" + m.group(1)) if m.group(1) in NASAL else "ं" + m.group(1), w)
    b = re.sub("[ङञणनम]\u094d(?=[कखगघचछजझटठडढतथदधपफबभम])", "ं", w)
    return {w, a, b}

def lookup(w):
    for f in nasal_forms(w):
        if f in D: return f, D[f]
    return None, None

def best_suffix(w, minlen=3):
    """Longest final compound member (≥ minlen chars) that is a dictionary headword."""
    for i in range(1, len(w) - minlen + 1):
        s = w[i:]
        if s[0] in "\u093e\u093f\u0940\u0941\u0942\u0943\u0947\u0948\u094b\u094c\u094d\u0902\u0903": continue
        k, e = lookup(s)
        if e: return k
    return None

def score(stem):
    k, e = lookup(stem)
    if e: return 1000 + len(stem)
    s = best_suffix(stem)
    return len(s) if s else 0

# ---------------------------------------------------------------- comparison texts
def norm_iast(t):
    t = re.sub(r"[ṅñṇnm](?=[kgcjṭḍtdpbśṣsh])", "ṃ", t)
    t = t.replace("ḥ", "")                                   # visarga / its sandhi variants
    t = re.sub(r"(ss|śś|ṣṣ)", lambda m: m.group(0)[0], t)
    return t

def deva_text_to_iast(t):
    t = clean(t)
    t = re.sub(r"\\[a-zA-Z]+\*?|[{}%~\\]|<[^>]+>", " ", t)
    t = re.sub(r"[^\u0900-\u097f\s]", " ", t)
    t = re.sub(r"[।॥०-९ऽ]", " ", t)
    return norm_iast(deva_to_iast(t))

def text_pair(iast_text):
    spaced = " " + re.sub(r"\s+", " ", iast_text) + " "
    return spaced, re.sub(r"\s+", "", iast_text)

def read(p): return open(p, encoding="utf-8").read()

SS = os.path.join(SRC, "stotrasamhita", "stotra-sangrahah", "stotras")
import csv
MAP = {r["namavali_file"].rsplit("/", 1)[-1][:-4]: r for r in
       csv.DictReader(open(os.path.join(SRC, "stotrasamhita", "namavali-manjari", "stotra-namavali-mapping.csv"), encoding="utf-8"))}

# GRETIL: Mahābhārata critical edition: main text (no *) and apparatus passages (*) kept separately
gretil = {"main": defaultdict(list), "app": defaultdict(list)}
for line in read(os.path.join(SRC, "gretil", "mbh_13_u.htm")).splitlines():
    m = re.match(r"13,(\d{3})\.(\S+)\s+(.*?)<BR>", line)
    if not m: continue
    adh = int(m.group(1)); kind = "app" if "*" in m.group(2) else "main"
    gretil[kind][adh].append(m.group(3))
def gretil_text(adh, kind): return text_pair(norm_iast(" ".join(gretil[kind][adh])))

COMPARE = {}   # list_id -> list of (label, (spaced, joined))
for key, r in MAP.items():
    lid = "SS:" + r["namavali_file"].rsplit(".", 1)[0]
    if r["stotra_source"].startswith("stotra-sangrahah/stotras/"):
        p = os.path.join(SS, r["stotra_source"].split("stotras/", 1)[1])
        if os.path.exists(p):
            COMPARE.setdefault(lid, []).append(("StotraSamhita stotra", text_pair(deva_text_to_iast(read(p)))))
COMPARE.setdefault("SS:1000/Vishnu_1000", []).extend([
    ("Mahābhārata crit. ed. 13.135 (GRETIL)", gretil_text(135, "main")),
    ("Mahābhārata crit. ed. 13.135 apparatus (GRETIL)", gretil_text(135, "app"))])
COMPARE.setdefault("SS:1000/Shiva_1008", []).extend([
    ("Mahābhārata crit. ed. 13.17 (GRETIL)", gretil_text(17, "main")),
    ("Mahābhārata crit. ed. 13.17 apparatus (GRETIL)", gretil_text(17, "app"))])
WS = os.path.join(SRC, "wikisource")
COMPARE["WS:आञ्जनेयसहस्रनामावलिः"] = [("Wikisource Āñjaneya stotra", text_pair(deva_text_to_iast(read(os.path.join(WS, "श्री_आञ्जनेय_सहस्रनामस्तोत्रम्.wiki")))))]
COMPARE["WS:गायत्री_सहस्रनामावली"] = [("Wikisource Gāyatrī stotra", text_pair(deva_text_to_iast(read(os.path.join(WS, "श्रीगायत्रीसहस्रनामस्तोत्रम्.wiki")))))]
lal2 = json.load(open(os.path.join(WORK, "lalita_ed2.json"), encoding="utf-8"))["lalita_ed2_tokens"]
COMPARE["WS:Lalita_1000"] = [("Wikisource Lalitā (2nd edition)", text_pair(deva_text_to_iast(" ".join(lal2)))),
                             ("Wikisource Lalitā with Bhāskararāya's Saubhāgyabhāskara", text_pair(deva_text_to_iast(read(os.path.join(WS, "श्रीललितासहस्रनामस्तोत्रम्_(सौभाग्यभास्करव्याख्यासहितम्).wiki"))))),
                             ("StotraSamhita Lalitā Triśatī stotra", text_pair(deva_text_to_iast(read(os.path.join(SS, "big", "LalitaTrishati.tex")))))]
# Sastry 1927 (OCR, old transliteration) for Viṣṇu
def skel(s):
    s = s.lower()
    s = s.replace("s'", "s").replace("sh", "s")
    s = re.sub(r"[āáàâ]", "a", s); s = re.sub(r"[īíìî]", "i", s); s = re.sub(r"[ūúùû]", "u", s)
    for a, b in [("ś", "s"), ("ṣ", "s"), ("ṭ", "t"), ("ḍ", "d"), ("ṇ", "n"), ("ṅ", "n"), ("ñ", "n"), ("ṃ", "m"),
                 ("ḥ", ""), ("ṛ", "r"), ("ri", "r"), ("ch", "c"), ("h", ""), ("ii", "i"), ("w", "v")]:
        s = s.replace(a, b)
    s = re.sub(r"[^a-z]", "", s)
    s = re.sub(r"(.)\1+", r"\1", s)
    return s
SASTRY = skel(read(os.path.join(SRC, "books", "Vishnu_Sahasranama_Sastry_1927_OCR.txt")))
COMPARE_SASTRY = {"SS:1000/Vishnu_1000"}

def core_iast(name_iast):
    w = norm_iast(name_iast)
    w = re.sub(r"(ān|[aāiīuūṛ]|[aāiīu]?[tnsṣdkc])$", "", w)
    return w

def attested(name_iast, spaced, joined):
    words = name_iast.split(" ")
    for w in words:
        c = core_iast(w)
        if len(c) >= 5:
            if c not in joined: return False
        else:
            if (" " + c) not in spaced: return False
    return True


DEITY_WORDS = (r"Viṣṇu|Kṛṣṇa|Hari\b|Nārāyaṇa|Śiva|Rudra|Mahādeva|Durgā|Pārvatī|Umā\b|Devī|Lakṣmī|Sarasvatī|"
               r"Gaṇeśa|Gaṇapati|Skanda|Kārttikeya|Rāma\b|Hanumat|Sūrya|the Sun\b|Gaṅgā|Lalitā|Brahmā|"
               r"the Supreme|Supreme Being|Supreme Spirit|goddess|a god\b|the deity|Vāsudeva|Śakti")
JUNK = re.compile(r"\s*\(?\s*(√|Nom\.|cl\.|Caus\.|Desid\.|Intens\.)")
def pick_gloss(ent):
    """Meaning shown for a name: 1. a sense that refers to a deity; 2. the first ordinary sense
    (not a grammar note, not 'N. of' some unrelated person/place/metre); 3. Apte's first sense."""
    mw = [g for g in ent.get("mw", []) if g[2]]
    good = [g for g in mw if not JUNK.match(g[2]) and "aor." not in g[2][:40]]
    for g in good:
        if re.search(DEITY_WORDS, g[2]): return g[2]
    for g in good:
        if not re.match(r"\s*(\(\w+\),\s*)?([mfn]\.\s*)?N\. of", g[2]): return g[2]
    ap = [g for g in ent.get("ap", []) if g[2]]
    if ap: return ap[0][2]
    return (good or mw)[0][2] if (good or mw) else ""

# ---------------------------------------------------------------- main loop
raw = json.load(open(os.path.join(WORK, "raw_names.json"), encoding="utf-8"))
out = []
GODDESS_LISTS = ("Annapurna", "Devasena", "Durga", "Ganga", "Goda", "Kamakshi", "Kaveri", "Lakshmi_108", "Saraswati",
                 "Shakti_divyasthaniya", "Sita", "Tulasi", "Valli", "Lalita", "गायत्री")
SAFE_INNER = {"f.ā", "m.a", "m.pron", "f.pron", "f.ī", "f.i", "m.i", "m.u", "ṛ-stem", "mat/vat", "in-stem", "an-stem"}
for r in raw:
    lid = r["list_id"]
    goddess = any(g in lid for g in GODDESS_LISTS)
    text = clean(r["raw"]) if r["form"] == "nominative" else clean(r["raw"]).replace("ऽ", " अ")
    text = re.sub(r"^श्री\s+", "", text)              # detached honorific श्री
    words = text.split()
    place = ""
    if "divyasthaniya" in lid and len(words) > 1:     # "<place, locative> <deity name>": keep the name
        place = " ".join(words[:-1]); words = words[-1:]
    elif r["form"] == "dative":
        words = join_split_compound(words)
    stems, names, rules = [], [], []
    for i, w in enumerate(words):
        last = i == len(words) - 1
        if r["form"] == "dative" and is_dative(w):
            cs = cands_dative(w)
            best = max(cs, key=lambda c: score(c[0])) if len(cs) > 1 else cs[0]
            if not last and best[2] not in SAFE_INNER:
                best = (w, w, "kept")
            stems.append(best[0]); names.append(best[1]); rules.append(best[2])
        elif r["form"] == "nominative":
            n = strip_nom(w); stems.append(n); names.append(n); rules.append("nom")
        else:
            stems.append(w); names.append(w); rules.append("kept")
    lr = rules[-1]
    gender = "F" if lr.startswith("f.") or r["form"] == "nominative" else "M" if lr.startswith("m.") else ("F" if goddess else "M")
    irregular = lr in ("kept", "unchanged")
    name = " ".join(names); stem = " ".join(stems)
    iast = deva_to_iast(name)
    # dictionary
    mwkey, ent = lookup(stem) if len(stems) == 1 else (None, None)
    dict_status, gloss, member = "", "", ""
    if ent:
        dict_status = "headword (MW" + (", Apte" if "ap" in ent else "") + ")" if "mw" in ent else "headword (Apte)"
        gloss = pick_gloss(ent)
    elif len(stems) == 1:
        member = best_suffix(stem) or ""
        if member:
            dict_status = "compound; final member in dictionary"
    # comparison texts
    checks = []
    for label, (spaced, joined) in COMPARE.get(r["list_id"], []):
        if attested(iast, spaced, joined): checks.append(label)
    if r["list_id"] in COMPARE_SASTRY:
        sk = skel(iast_to_english(iast))
        if len(sk) >= 4 and sk in SASTRY: checks.append("Sastry 1927 (Śaṅkara bhāṣya tr.)")
    out.append(dict(r, stem=stem, name=name, iast=iast, english=iast_to_english(iast),
                    short=short_form(iast_to_english(iast), iast) if gender != "F" else "",
                    rules="+".join(rules), gender=gender, n_words=len(names), place=place, irregular=irregular,
                    dict_status=dict_status, dict_key=mwkey or "", dict_member=member, gloss=gloss,
                    text_checks=checks, compare_available=[l for l, _ in COMPARE.get(r["list_id"], [])] +
                    (["Sastry 1927 (Śaṅkara bhāṣya tr.)"] if r["list_id"] in COMPARE_SASTRY else [])))

json.dump(out, open(os.path.join(WORK, "analyzed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
# summary
from collections import Counter
tot = Counter(); ok = Counter(); dic = Counter()
for o in out:
    tot[o["list_id"]] += 1
    if o["text_checks"]: ok[o["list_id"]] += 1
    if o["dict_status"]: dic[o["list_id"]] += 1
for k in tot:
    print(f"{k:45s} n={tot[k]:5d}  text-confirmed={ok[k]:5d}  dict={dic[k]:5d}  cmp={len(out and [1])}")
