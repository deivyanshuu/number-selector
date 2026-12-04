"""For every '...-mātā' (mother) name in the lists, build Sanskrit-correct alternatives that keep the meaning
'mother (of ...)', apply sandhi, and check each alternative against:
  1. the 60 name lists (is it itself a traditional name?)
  2. the full downloaded text corpus (stotras, Wikisource, Mahābhārata, Amarakośa)
  3. the Monier-Williams / Apte dictionaries
Writes work/mata_alternatives.json, mata_alternatives.csv and a sheet in Divine_Names_Master.xlsx."""
import csv, glob, json, os, re, sys
from collections import OrderedDict, defaultdict
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sanskrit import deva_to_iast, iast_to_english, clean
import dictionaries

ROOT = os.path.join(HERE, ".."); SRC = os.path.join(ROOT, "sources"); WORK = os.path.join(ROOT, "work")
D = dictionaries.load()
data = json.load(open(os.path.join(WORK, "analyzed.json"), encoding="utf-8"))

# ------------------------------------------------------------------ synonyms of mātā ("mother")
# evidence strings are shown in the output so every claim can be checked
SYN = OrderedDict([
    ("जननी", dict(kind="exact", rank=1, ev="Amarakośa 2.5.585 'janayitrī prasūr mātā jananī' (four words for mother); "
                  "Amarakośa 1.1.63-64 gives both lokamātā and lokajananī as names of Lakṣmī; MW jananī 'a mother'")),
    ("अम्बा", dict(kind="exact", rank=2, ev="MW ambā 'a mother, good woman'; also N. of Durgā")),
    ("अम्बिका", dict(kind="exact", rank=3, ev="MW ambikā 'mother'; Amarakośa 1.1.90 lists Ambikā as a name of Pārvatī")),
    ("जनयित्री", dict(kind="exact (rare in names)", rank=4, ev="Amarakośa 2.5.585; MW janayitrī 'a mother'")),
    ("जनित्री", dict(kind="exact (rare in names)", rank=5, ev="MW, Apte janitrī 'a mother'")),
    ("प्रसू", dict(kind="exact (rare in names)", rank=6, ev="Amarakośa 2.5.585; Apte prasū 'a mother' (also 'a mare' when alone)")),
])
NEAR = OrderedDict([
    ("धात्री", "near, NOT the same: dhātrī = nurse / foster-mother / upholder (Amarakośa 3.3.714 'dhātrī syād upamātā', MW 'nurse, midwife, mother')"),
    ("ईश्वरी", "different meaning: īśvarī = ruler, sovereign goddess (Sarveśvarī = 'ruler of all', not 'mother of all')"),
    ("ईशी", "different meaning: īśī = ruler (Sarveśī = 'ruler of all')"),
])

V = "\u094d"
def join(first, second):
    """Join compound members with sandhi. Returns (word, note) or (None, reason) when the join is awkward."""
    if first == "":
        return second, ""
    starts_vowel = second[0] == "अ"
    if first.endswith("त्"):                                   # jagat
        if starts_vowel: return first[:-2] + "द" + second[1:], "t + a → da (jagad-ambā)"
        if second[0] == "ज": return first[:-2] + "ज्" + second, "t + j → jj (jagaj-jananī)"
        if second[0] in "धद": return first[:-2] + "द्" + second, "t + dh → ddh (jagad-dhātrī)"
        return first + second, ""
    if first.endswith("सरो") and second[0] in "पकखफ":           # saras: -as before voiceless → -aḥ (saraḥ-prasū)
        return first[:-1] + "ः" + second, "-as + p → -aḥp (saraḥ-prasū)"
    if first.endswith("र्"):                                   # gīr ('speech')
        if starts_vowel: return None, "gir + a-: stem vowel changes, avoided"
        return first + second, ""
    if starts_vowel:
        last = first[-1]
        if last in "ा" or last not in "ािीुूृेैोौंः" + V:       # ends in -a or -ā  →  ā
            base = first if last == "ा" else first + "ा"
            return base + second[1:], "a/ā + a → ā (sarv-āmbā)"
        if last in "िी":
            return None, "i/ī + a → ya (e.g. kavyambā): sounds like a different word, avoided"
        if last in "ुू":
            return None, "u + a → va (e.g. bhikṣvambā): awkward, avoided"
        return None, "vowel sandhi makes the name unclear, avoided"
    return first + second, ""

# ------------------------------------------------------------------ text corpus (IAST, de-accented)
def deva_text_to_iast(t):
    t = clean(t)
    t = re.sub(r"\\[a-zA-Z]+\*?|[{}%~\\]|<[^>]+>", " ", t)
    t = re.sub(r"[^\u0900-\u097f\s]", " ", t)
    t = re.sub(r"[।॥०-९ऽ]", " ", t)
    return deva_to_iast(t)

corpus = {}
for p in glob.glob(os.path.join(SRC, "stotrasamhita", "**", "*.tex"), recursive=True) + glob.glob(os.path.join(SRC, "wikisource", "*.wiki")):
    corpus[os.path.relpath(p, SRC)] = deva_text_to_iast(open(p, encoding="utf-8").read())
for p in [os.path.join(SRC, "gretil", "mbh_13_u.htm"), os.path.join(SRC, "gretil", "amarakosha_namalinganushasana.txt")]:
    corpus[os.path.relpath(p, SRC)] = clean(open(p, encoding="utf-8").read())
def nrm(t): return re.sub(r"[ṅñṇnm](?=[kgcjṭḍtdpbśṣsh])", "ṃ", t)
corpus = {k: nrm(v) for k, v in corpus.items()}

def corpus_hits(iast):
    """Inflected occurrences of a feminine ā / ī / ū stem in the corpus."""
    w = nrm(iast)
    if w.endswith("ā"):   pat = re.escape(w[:-1]) + r"(ā|e\b|a\b)(?!ik)"
    elif w.endswith("ī"): pat = re.escape(w[:-1]) + r"(ī|i\b|y)"
    elif w.endswith("ū"): pat = re.escape(w[:-1]) + r"(ū|v)"
    else:                 pat = re.escape(w)
    # short words must stand alone; long ones may also occur inside a longer compound
    rx = re.compile((r"(?<![a-zāīūṛḷṃḥśṣṭḍṇñṅ])" if len(w) < 8 else "") + pat)
    files = [k for k, v in corpus.items() if rx.search(v)]
    return files

def short_src(f):
    f = f.replace("\\", "/")
    if "amarakosha" in f: return "Amarakośa"
    if "mbh_13" in f: return "Mahābhārata 13 (crit. ed.)"
    if f.startswith("wikisource/"): return "Wikisource: " + f.split("/")[-1][:-5]
    return "StotraSamhita: " + f.split("/")[-1][:-4]

# ------------------------------------------------------------------ list attestation
def nkey(w): return re.sub("[ङञणनम]\u094d(?=[कखगघचछजझटठडढतथदधपफबभम])", "ं", w)
in_lists = defaultdict(list)
for r in data:
    in_lists[nkey(r["name"])].append(f'{r["list_title"]} #{r["number"]}')

GODDESS_WORDS = r"mother|brings forth|bearing|bore |Durgā|Pārvatī|Lakṣmī|Gaṅgā|Sarasvatī|Aditi|goddess|Gaurī|Umā"
def dict_entry(w):
    """(text, meaning_ok) - all MW/Apte senses are read; meaning_ok is False when the dictionary gives
    the word a sense that has nothing to do with 'mother' or a goddess (e.g. kāmajananī = betel-pepper)."""
    for k in {w, nkey(w), re.sub("ं(?=[कखगघ])", "ङ्", w)}:
        if k in D:
            senses = D[k].get("mw", []) + D[k].get("ap", [])
            ok = any(re.search(GODDESS_WORDS, g[2]) for g in senses)
            g = senses[0]
            return ("MW" if "mw" in D[k] else "Apte") + ": " + "; ".join(x[2][:90] for x in senses[:2]), ok
    return "", True

DEVA_KEYS = [k for k in D if len(k) > 4]
def longer_compounds(w):
    """Dictionary headwords that END in the alternative (e.g. tri-jagaj-jananī contains jagaj-jananī)."""
    if len(w) < 5: return []
    res = []
    for k in DEVA_KEYS:
        if k.endswith(w) and k != w:
            senses = D[k].get("mw", []) + D[k].get("ap", [])
            res.append(deva_to_iast(k) + " ‘" + senses[0][2][:60] + "’")
    return res[:3]

# ------------------------------------------------------------------ the mother names
MEANING_X = {}   # filled from dictionary for the first member
groups = OrderedDict()
for r in data:
    n = r["name"]
    if not n.endswith("माता") or r["n_words"] != 1:
        continue
    first = n[:-4]
    note = ""
    if "निर्माता" in n:  continue          # vi-nir-mātṛ 'creator' (√mā 'to build'), not 'mother'
    if r["gender"] == "M": continue        # Śiva/Viṣṇu called 'mātā' (MW also: mātṛ m. 'measurer, knower')
    if first.endswith("र्") and first != "गीर्": first = first
    groups.setdefault(n, dict(first=first, refs=[], deities=OrderedDict()))
    groups[n]["refs"].append(f'{r["list_title"]} #{r["number"]}')
    groups[n]["deities"][r["deity"]] = 1

# the sandhi-final form of the first member as it stands before mātā (jagan-mātā → jagat, gīr-mātā → gīr)
def underlying(first):
    if first.endswith("न्") and first[:-2] == "जग": return "जगत्"
    return first

rows, out = [], []
for name, g in groups.items():
    x = underlying(g["first"])
    iast = deva_to_iast(name)
    orig_lists = g["refs"]
    alts = []
    syns = list(SYN.items())
    if x == "वीर":     # Amarakośa 2.5.559: vīramātā tu vīrasūḥ
        syns.append(("सू", dict(kind="exact (classical synonym of this very name)", rank=0,
                                ev="Amarakośa 2.5.559 'vīramātā tu vīrasūḥ'; MW vīrasū 'the mother of a hero'")))
    for syn, info in syns:
        w, note = join(x, syn)
        if not w:
            alts.append(dict(alt=None, syn=syn, reason=note)); continue
        wi = deva_to_iast(w)
        lists = in_lists.get(nkey(w), [])
        hits = corpus_hits(wi)
        de, meaning_ok = dict_entry(w)
        longer = longer_compounds(w) if x else []
        warn = "" if meaning_ok else "⚠ the dictionary gives this word another meaning – avoid"
        if not meaning_ok: level = "X · avoid (other dictionary meaning)"
        elif lists: level = "A · traditional name in the lists"
        elif de: level = "B · dictionary headword"
        elif hits or longer: level = "C · occurs in the texts / inside a dictionary compound"
        else: level = "D · grammatically correct, not attested in these sources"
        alts.append(dict(alt=w, iast=wi, english=iast_to_english(wi), english_v=iast_to_english(wi, w_after_consonant=False),
                         syn=syn, kind=info["kind"], rank=info["rank"], sandhi=note, lists=lists,
                         texts=sorted({short_src(f) for f in hits}), dict=de, longer=longer, level=level, warn=warn,
                         evidence=info["ev"]))
    good = [a for a in alts if a["alt"] and not a["warn"]]
    good.sort(key=lambda a: (a["level"][0], a["rank"]))
    common = [a for a in good if a["rank"] <= 3 or a["level"][0] in "AB"]
    out.append(dict(name=name, iast=iast, english=iast_to_english(iast), first=x, first_iast=deva_to_iast(x),
                    deities=", ".join(g["deities"]), refs="; ".join(orig_lists), alts=alts,
                    recommended=[a["english"] for a in common[:3]]))

# "Sarveśvarī / Sarveśī" etc.: ruler-words, for the explanation only
def ruler_forms(x):
    res = []
    for suf in ("ईश्वरी", "ईशी"):
        if not x or x.endswith("त्"): continue
        if x[-1] not in "ािीुूृेैोौंः" + V:   w = x + "े" + suf[1:]          # a + ī → e   (sarva + īśvarī → sarveśvarī)
        elif x.endswith("ा"):                  w = x[:-1] + "े" + suf[1:]
        else: continue
        if in_lists.get(nkey(w)):          # only real, attested names (to show the meaning difference)
            res.append((w, in_lists.get(nkey(w), [])))
    return res

MEANING = {"जगत्": "mother of the world", "तीर्थ": "mother of the holy waters / pilgrim places", "देव": "mother of the gods",
    "नदीनदसरो": "mother of rivers, streams and lakes", "विश्व": "mother of the universe", "भिक्षु": "mother of the ascetics",
    "": "mother", "गुण": "mother of the guṇas (qualities)", "गीर्": "mother of speech", "श्री": "the auspicious (holy) mother",
    "सर्व": "mother of all", "सिद्ध": "mother of the Siddhas (perfected ones)", "मन्त्र": "mother of mantras",
    "महा": "the great mother", "ब्रह्म": "mother of Brahmā / of the Veda", "बीज": "mother of the seed (syllables)",
    "कुल": "mother of the family / clan", "काव्य": "mother of poetry", "कवि": "mother of poets",
    "त्रि": "mother of the three (worlds)", "योग": "mother of yoga", "योगि": "mother of yogis", "स्कन्द": "mother of Skanda",
    "वृद्ध": "the elder mother", "भीष्म": "mother of Bhīṣma", "लोक": "mother of the world(s)", "लव": "mother of Lava",
    "वीर": "mother of heroes", "काम": "mother of Kāma (desire)", "राम": "mother of Rāma", "गो": "mother of cows (also: of speech, of the earth)"}
EXCLUDED = [
    ("vinirmātā (Śiva Sahasranāma #851, #935)", "vi-nir-mātṛ = 'creator, builder' (from √mā 'to measure out, build') – not 'mother'"),
    ("mātāmaha (Rāma Sahasranāma #594)", "'maternal grandfather' – a different word"),
    ("mātā as a name of Śiva / Veṅkaṭeśvara / Lakṣmī-Nṛsiṃha", "masculine; the god called 'mother' (MW also gives mātṛ m. 'measurer, knower') – not a girl's name"),
    ("bhrātā pitā mātā māruti (Āñjaneya #424)", "a phrase ('brother, father, mother'), not a single name"),
]
for o in out:
    o["meaning"] = MEANING.get(o["first"], "")
    o["ruler_forms"] = [dict(deva=w, iast=deva_to_iast(w), english=iast_to_english(deva_to_iast(w)), lists=l) for w, l in ruler_forms(o["first"])]
json.dump(dict(names=out, excluded=EXCLUDED), open(os.path.join(WORK, "mata_alternatives.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ------------------------------------------------------------------ table rows
for o in out:
    for a in o["alts"]:
        if not a["alt"]: continue
        rows.append(OrderedDict([
            ("Original name", o["english"]), ("Original IAST", o["iast"]), ("Meaning", o["meaning"]),
            ("Deities", o["deities"]), ("Original found in", o["refs"]),
            ("Recommended", "★" if a["english"] in o["recommended"] else ""),
            ("Alternative", a["english"]), ("Also spelt", a["english_v"] if a["english_v"] != a["english"] else ""),
            ("Alternative IAST", a["iast"]), ("Alternative Devanagari", a["alt"]),
            ("Same meaning?", "yes – " + deva_to_iast(a["syn"]) + " = mother (" + a["kind"] + ")"),
            ("Evidence level", a["level"]), ("Warning", a["warn"]),
            ("Itself a name in the lists", "; ".join(a["lists"])), ("Dictionary", a["dict"]),
            ("Inside longer dictionary compounds", "; ".join(a["longer"])),
            ("Occurs in texts", "; ".join(a["texts"][:6])), ("Sandhi", a["sandhi"]),
            ("Why the word means mother", a["evidence"]),
        ]))
    for rf in o["ruler_forms"]:
        rows.append(OrderedDict([
            ("Original name", o["english"]), ("Original IAST", o["iast"]), ("Meaning", o["meaning"]),
            ("Deities", o["deities"]), ("Original found in", o["refs"]), ("Recommended", ""),
            ("Alternative", rf["english"]), ("Also spelt", iast_to_english(rf["iast"], w_after_consonant=False) if "v" in rf["iast"] else ""),
            ("Alternative IAST", rf["iast"]), ("Alternative Devanagari", rf["deva"]),
            ("Same meaning?", "NO – īśvarī / īśī = ruler, sovereign (" + o["first_iast"] + "-īśvarī = 'ruler of " + o["first_iast"] + "')"),
            ("Evidence level", "— different meaning"), ("Warning", "changes the meaning from 'mother' to 'ruler'"),
            ("Itself a name in the lists", "; ".join(rf["lists"])), ("Dictionary", ""), ("Inside longer dictionary compounds", ""),
            ("Occurs in texts", ""), ("Sandhi", "a + ī → e"), ("Why the word means mother", ""),
        ]))
LEVEL_ORDER = {"A": 0, "B": 1, "C": 2, "D": 3, "—": 4, "X": 5}
rows.sort(key=lambda r: (r["Original name"], LEVEL_ORDER[r["Evidence level"][0]], r["Recommended"] != "★", r["Alternative"]))

with open(os.path.join(ROOT, "mata_alternatives.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

# ------------------------------------------------------------------ workbook sheet
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
xl = os.path.join(ROOT, "Divine_Names_Master.xlsx")
wb = load_workbook(xl)
if "Mata alternatives" in wb.sheetnames: del wb["Mata alternatives"]
ws = wb.create_sheet("Mata alternatives", 2)
cols = list(rows[0].keys()); ws.append(cols)
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="7A2E0E"); c.alignment = Alignment(wrap_text=True, vertical="top")
fills = {"A": "E2F0D9", "B": "EAF3E0", "C": "FFF8E1", "D": "FFFFFF", "—": "F2F2F2", "X": "F8D7DA"}
for r in rows:
    ws.append([r[c] for c in cols])
    lv = r["Evidence level"][0]
    for c in ws[ws.max_row]: c.fill = PatternFill("solid", fgColor=fills[lv])
ws.freeze_panes = "H2"; ws.auto_filter.ref = ws.dimensions
for i, c in enumerate(cols, 1):
    ws.column_dimensions[get_column_letter(i)].width = min(55, max(9, max(len(str(r[c])) for r in rows) + 2))
wb.save(xl)

# print a compact review
for o in out:
    print(f'\n## {o["english"]} ({o["iast"]}) — {o["meaning"]} — {o["deities"]}  ★ {", ".join(o["recommended"])}')
    for a in o["alts"]:
        if a["alt"]:
            print(f'   {a["english"]:22s} {a["iast"]:22s} {a["level"][:1]}  lists={len(a["lists"])} texts={len(a["texts"])} dict={"y" if a["dict"] else "-"} longer={len(a["longer"])} {a["warn"]}')
    if o["ruler_forms"]: print("   ruler-forms:", ", ".join(f'{r["iast"]}{"[in lists]" if r["lists"] else ""}' for r in o["ruler_forms"]))
print("\nrows", len(rows))
