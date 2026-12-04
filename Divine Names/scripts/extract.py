"""Extract every name from the downloaded nāmāvalis / stotras into work/raw_names.json.
Each record: list_id, list_title, deity, kind, source_text, number, raw (as printed), form ('dative' or 'nominative')."""
import csv, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "sources")
WORK = os.path.join(HERE, "..", "work")
NM = os.path.join(SRC, "stotrasamhita", "namavali-manjari")
WS = os.path.join(SRC, "wikisource")

DEV = re.compile(r"[\u0900-\u097f\u200c\u200d\s]+")

# Deity + scriptural source for each StotraSamhita file (from file colophons / mapping csv)
GODDESS = {"Annapurna", "Devasena", "Durga", "Ganga", "Ganga_108_2", "Goda", "Kamakshi", "Kaveri", "Lakshmi",
           "Saraswati", "Shakti_divyasthaniya", "Sita", "Sita_Ramarahasya", "Tulasi", "Valli", "Lalita"}


def tex_names(path):
    """Lines of the form  <name>~नमः\\  (optionally ॐ-prefixed, with \\hfill numbers)."""
    out = []
    for line in open(path, encoding="utf-8"):
        if "नमः" not in line or line.lstrip().startswith("%"):
            continue
        line = re.sub(r"\\hfill.*", "", line)
        line = re.sub(r"\\devanumber\{[^}]*\}|\\[a-zA-Z]+\*?(\{[^}]*\})?", " ", line)
        for part in re.split(r"नमः", line)[:-1]:          # some lines hold 2 names (Ardhanārīśvara pairs)
            name = part.replace("~", " ")
            name = re.sub(r"[।॥|\\{}0-9०-९.,;:!?()\[\]-]", " ", name)
            name = re.sub(r"^\s*(ॐ|ओं)\s*", "", name).strip()
            name = re.sub(r"\s+", " ", name)
            if name:
                out.append(name)
    return out


def colophon(path):
    t = open(path, encoding="utf-8").read()
    m = re.search(r"॥\s*इति\s*([^॥]+)॥", t.replace("\\\\", " ").replace("\\-", ""))
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def chapt(path):
    t = open(path, encoding="utf-8").read()
    m = re.search(r"\\(?:chapt|sect)\{([^}]+)\}", t)
    return m.group(1) if m else ""


records = []
def add(list_id, title, deity, kind, source_text, names, form, origin):
    for i, n in enumerate(names, 1):
        records.append(dict(list_id=list_id, list_title=title, deity=deity, kind=kind, scripture=source_text,
                            number=i, raw=n, form=form, origin=origin))

mapping = {r["namavali_file"]: r for r in csv.DictReader(open(os.path.join(NM, "stotra-namavali-mapping.csv"), encoding="utf-8"))}
for folder, kind in [("1000", "Sahasranāma (1000 names)"), ("300", "Triśatī (300 names)"),
                     ("100", "Aṣṭottaraśata (108 names)"), ("small", "Short list")]:
    d = os.path.join(NM, folder)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".tex"): continue
        key = fn[:-4]
        if key.startswith("Rudra_300"):   # Vedic namakam (accented mantras) - not a name list in the usual sense
            continue
        p = os.path.join(d, fn)
        m = mapping.get(f"{folder}/{fn}", {})
        base = key.rsplit("_", 1)[0] if key not in GODDESS else key
        deity = m.get("deity") or base
        add(f"SS:{folder}/{key}", m.get("text") or chapt(p), deity, kind, colophon(p),
            tex_names(p), "dative", f"StotraSamhita namavali-manjari/{folder}/{fn}")

# Wikisource nāmāvalis (lower editorial quality: used only with confirmation from a 2nd source)
def ws_namavali(fn):
    out = []
    t = open(os.path.join(WS, fn), encoding="utf-8").read()
    for line in t.splitlines():
        if "नमः" not in line: continue
        line = re.sub(r"<[^>]+>|'''|\{\{[^}]*\}\}", " ", line)
        for part in line.split("नमः")[:-1]:
            name = re.sub(r"[।॥|0-9०-९.,;:!?()\[\]\t-]", " ", part)
            name = re.sub(r"^\s*(ॐ|ओं)\s*", "", name)
            name = re.sub(r"^\s*(ह्रीं|श्रीं|ऐं|क्लीं|क्ष्रौं|सौः)\s+", "", name)
            name = re.sub(r"\s+", " ", name).strip()
            if name: out.append(name)
    return out

for fn, title, deity, kind in [
    ("आञ्जनेयसहस्रनामावलिः.wiki", "Āñjaneya Sahasranāmāvali", "Hanumān", "Sahasranāma (1000 names)"),
    ("वेङ्कटेश्वरसहस्रनामावलि.wiki", "Veṅkaṭeśvara Sahasranāmāvali", "Veṅkaṭeśvara", "Sahasranāma (1000 names)"),
    ("गायत्री_सहस्रनामावली.wiki", "Gāyatrī Sahasranāmāvali", "Gāyatrī", "Sahasranāma (1000 names)"),
    ("लक्ष्मीनृसिंहसहस्रनामावलि.wiki", "Lakṣmīnṛsiṃha Sahasranāmāvali", "Narasiṃha", "Sahasranāma (1000 names)"),
]:
    add("WS:" + fn[:-5], title, deity, kind, "", ws_namavali(fn), "dative", "Sanskrit Wikisource: " + fn[:-5])

# Lalitā Sahasranāma: the stotra prints each name as a separate word (it has no filler words), so the
# verse lines of the Wikisource edition are split on spaces.  The 2nd Wikisource edition is used to confirm.
def lalita_tokens(fn):
    t = open(os.path.join(WS, fn), encoding="utf-8").read()
    start = t.index("श्रीमाता")
    end_m = re.search(r"अनाद्यन्त\S*|लिताम्बिका\s*॥\s*१८२", t[start:])
    # body runs to the verse numbered १८२ (182 verses of names)
    m = re.search(r"॥\s*१८२\s*॥", t[start:])
    body = t[start:start + m.end()] if m else t[start:]
    body = re.sub(r"ओर्\s+\S+", " ", body)            # inline variant readings: "ओर् <variant>" (= "or ...")
    body = re.sub(r"<[^>]+>|॥\s*[०-९]+\s*॥|[।॥]", " ", body)
    body = re.sub(r"[–—-]", "", body)              # the 2nd edition hyphenates compounds
    toks = [w for w in re.split(r"\s+", body) if re.search(r"[\u0900-\u097f]", w)]
    out = []
    for w in toks:
        if w == "ॐ": continue
        # two names fused by vowel sandhi are written with an avagraha: सर्वारुणाऽनवद्याङ्गी = सर्वारुणा + अनवद्याङ्गी
        w = w.replace("ाऽऽ", "ा	आ").replace("ाऽ", "ा	अ")
        out.extend(w.split("	"))
    return out

lal1 = lalita_tokens("श्रीललितासहस्रनामस्तोत्रम्.wiki")
lal2 = lalita_tokens("श्री_ललितासहस्रनामस्तोत्रम्.wiki")
add("WS:Lalita_1000", "Lalitā Sahasranāma", "Lalitā", "Sahasranāma (1000 names)",
    "Brahmāṇḍa Purāṇa, Lalitopākhyāna", lal1, "nominative", "Sanskrit Wikisource: श्रीललितासहस्रनामस्तोत्रम्")
json.dump({"lalita_ed2_tokens": lal2}, open(os.path.join(WORK, "lalita_ed2.json"), "w", encoding="utf-8"), ensure_ascii=False)

os.makedirs(WORK, exist_ok=True)
json.dump(records, open(os.path.join(WORK, "raw_names.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
from collections import Counter
c = Counter(r["list_id"] for r in records)
for k, v in c.items(): print(f"{v:5d}  {k}")
print("total", len(records), "| lalita ed2 tokens", len(lal2))
