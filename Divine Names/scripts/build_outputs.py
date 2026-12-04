"""Merge analysed names into the master list and write the Excel workbook + CSVs."""
import csv, json, os, re, sys, datetime
from collections import defaultdict, OrderedDict
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sanskrit import deva_to_iast, iast_to_english, short_form
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = os.path.join(HERE, ".."); WORK = os.path.join(ROOT, "work")
data = json.load(open(os.path.join(WORK, "analyzed.json"), encoding="utf-8"))

# ------------------------------------------------------------------ list catalogue
LIST_INFO = {}
for r in data:
    LIST_INFO.setdefault(r["list_id"], dict(title=r["list_title"], deity=r["deity"], kind=r["kind"],
                                            scripture=r["scripture"], origin=r["origin"], n=0,
                                            compare=r["compare_available"]))
    LIST_INFO[r["list_id"]]["n"] += 1
LIST_INFO["SS:1000/Ganga_1000"].update(title="Gaṅgā Sahasranāma", deity="Gaṅgā")
for k, v in LIST_INFO.items():
    v["scripture_iast"] = deva_to_iast(v["scripture"]) if v["scripture"] else ""
    v["publisher"] = "StotraSamhita (proofread)" if k.startswith("SS:") else "Sanskrit Wikisource"

def short_list(lid):
    t = LIST_INFO[lid]["title"]
    return t

# ------------------------------------------------------------------ helpers
def syllables(iast): return len(re.findall(r"ai|au|[aāiīuūṛṝḷeo]", iast))

def variants(iast, eng, short):
    v = OrderedDict()
    def add(x):
        if x and x != eng and x != short: v[x] = 1
    add(iast_to_english(iast, w_after_consonant=False))                                # Sarasvati / Saraswati
    if "ś" in iast: add(iast_to_english(iast.replace("ś", "s")))                       # Siva, Sankara, Sri
    if "kṣ" in iast: add(iast_to_english(iast.replace("kṣ", "x")))                     # Laxmi
    if "jñ" in iast: add(iast_to_english(iast).replace("Jn", "Gy").replace("jn", "gy"))  # Gyan
    if "cc" in iast: add(eng.replace("chchh", "chh").replace("chch", "ch"))            # Sachidananda
    if short:
        for x in list(v): add(x[:-1] if x.endswith("a") else None)
    return ", ".join(v)

def norm_key(deva):
    k = re.sub("[ङञणनम]्(?=[कखगघचछजझटठडढतथदधपफबभम])", "ं", deva)
    return k.replace("ऽ", "")

# ------------------------------------------------------------------ merge
groups = OrderedDict()
for r in data:
    if r["irregular"]: continue
    key = (norm_key(r["name"]), r["gender"])
    groups.setdefault(key, []).append(r)

master = []
for (k, g), rs in groups.items():
    r0 = rs[0]
    lists = OrderedDict()
    for r in rs: lists.setdefault(r["list_id"], []).append(r["number"])
    refs = "; ".join(f"{short_list(l)} #{','.join(map(str, n))}" for l, n in lists.items())
    deities = ", ".join(OrderedDict((LIST_INFO[l]["deity"], 1) for l in lists))
    # independent attestations
    src = OrderedDict()
    for l in lists: src["List: " + LIST_INFO[l]["publisher"] + " · " + LIST_INFO[l]["title"]] = 1
    for r in rs:
        for c in r["text_checks"]: src["Text: " + c] = 1
    dict_status = next((r["dict_status"] for r in rs if r["dict_status"].startswith("headword")), r0["dict_status"])
    if dict_status.startswith("headword"):
        if "MW" in dict_status: src["Dictionary: Monier-Williams"] = 1
        if "Apte" in dict_status: src["Dictionary: Apte"] = 1
    n_src = len(src)
    publishers = {LIST_INFO[l]["publisher"] for l in lists}
    if n_src >= 3: status = "Verified (3+ sources)"
    elif n_src == 2: status = "Confirmed (2 sources)"
    else: status = "Single source"
    gloss = next((r["gloss"] for r in rs if r["gloss"]), "")
    member = next((r["dict_member"] for r in rs if r["dict_member"]), "")
    iast = r0["iast"]; eng = r0["english"]; short = r0["short"]
    single = r0["n_words"] == 1
    syl = syllables(iast)
    suit = "phrase (not a single name)" if not single else ("long (6+ syllables)" if syl >= 6 else "yes")
    master.append(OrderedDict([
        ("English", eng), ("Short form", short), ("Other spellings", variants(iast, eng, short)),
        ("IAST", iast), ("Devanagari", r0["name"]), ("Stem", r0["stem"]), ("Gender", g),
        ("Syllables", syl), ("Single-word name", suit),
        ("Deities", deities), ("No. of lists", len(lists)), ("Found in (list #number)", refs),
        ("Dictionary", dict_status or "not in dictionary (compound)"),
        ("Meaning (Monier-Williams / Apte)", gloss if gloss else (f"[final member: {deva_to_iast(member)}]" if member else "")),
        ("Independent sources", n_src), ("Status", status), ("Sources confirming", " | ".join(src)),
    ]))

master.sort(key=lambda m: (m["English"].lower(), m["Gender"]))

# ------------------------------------------------------------------ all entries (list order)
entries = []
for r in data:
    entries.append(OrderedDict([
        ("List", LIST_INFO[r["list_id"]]["title"]), ("Deity", LIST_INFO[r["list_id"]]["deity"]), ("No.", r["number"]),
        ("As printed (nāmāvali)", r["raw"]), ("Name (Devanagari)", r["name"]), ("IAST", r["iast"]),
        ("English", r["english"]), ("Short form", r["short"]), ("Gender", r["gender"]),
        ("Grammar rule", r["rules"]), ("Place (divyasthāna lists)", r["place"]),
        ("Dictionary", r["dict_status"]), ("Confirmed in texts", " | ".join(r["text_checks"])),
        ("Comparison texts available", " | ".join(r["compare_available"])),
        ("Note", "plural / mantra / irregular form in source: excluded from master list" if r["irregular"] else ""),
    ]))

# ------------------------------------------------------------------ sources sheet
src_rows = []
for lid, v in LIST_INFO.items():
    rs = [r for r in data if r["list_id"] == lid]
    conf = sum(1 for r in rs if r["text_checks"])
    dic = sum(1 for r in rs if r["dict_status"].startswith("headword"))
    src_rows.append(OrderedDict([
        ("List", v["title"]), ("Deity", v["deity"]), ("Type", v["kind"]), ("Names extracted", v["n"]),
        ("Scriptural source (colophon)", v["scripture_iast"]), ("Edition used", v["publisher"]),
        ("File", v["origin"]), ("Cross-checked against", " | ".join(v["compare"]) or "— (no 2nd text; verified via other lists + dictionaries)"),
        ("Names confirmed in 2nd text", f"{conf} ({conf * 100 // max(1, v['n'])}%)" if v["compare"] else "n/a"),
        ("Exact dictionary headword", f"{dic} ({dic * 100 // max(1, v['n'])}%)"),
    ]))

# ------------------------------------------------------------------ write
def sheet(wb, title, rows, widths=None, freeze="B2"):
    ws = wb.create_sheet(title)
    if not rows: return ws
    cols = list(rows[0].keys())
    ws.append(cols)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="7A2E0E")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in rows: ws.append([r[c] for c in cols])
    ws.freeze_panes = freeze
    ws.auto_filter.ref = ws.dimensions
    for i, c in enumerate(cols, 1):
        w = (widths or {}).get(c)
        if w is None:
            w = min(60, max(10, max(len(str(r[c])) for r in rows[:400]) + 2))
        ws.column_dimensions[get_column_letter(i)].width = w
    return ws

wb = Workbook(); readme = wb.active; readme.title = "Read me"
today = datetime.date.today().isoformat()
verified = sum(1 for m in master if m["Status"].startswith("Verified"))
confirmed = sum(1 for m in master if m["Status"].startswith("Confirmed"))
shortlist = [m for m in master if m["Single-word name"] == "yes" and m["Status"].startswith("Verified")
             and 2 <= m["Syllables"] <= 5]
lines = [
    ("Divine names from Sahasranāmas and Aṣṭottaraśatanāmāvalis", True),
    (f"Built {today}. {len(data)} name entries from {len(LIST_INFO)} lists → {len(master)} unique names "
     f"({verified} verified by 3+ independent sources, {confirmed} by 2).", False),
    ("", False),
    ("SHEETS", True),
    ("Baby-name shortlist – single-word names, 2–5 syllables, verified by 3+ sources.", False),
    ("Master list – every unique name (one row per name + gender) with spellings, meaning, where it occurs and how it was verified.", False),
    ("All entries – every line of every list, in the original order, with the original nāmāvali text.", False),
    ("Sources – each list, its scriptural origin, the edition used and what it was checked against.", False),
    ("Books – public-domain books that were downloaded, and reputed modern name books (copyrighted, not downloaded).", False),
    ("", False),
    ("HOW NAMES WERE VERIFIED", True),
    ("1. Name lists (nāmāvalis) come from proofread editions: StotraSamhita (GitHub, stotrasamhita) and Sanskrit Wikisource.", False),
    ("2. Each nāmāvali gives names in the dative ('…āya namaḥ'). They were converted back to the name form by Sanskrit grammar rules "
     "(केशवाय → केशव, विष्णवे → विष्णु, साक्षिणे → साक्षी, आत्मने → आत्मा, श्रीमते → श्रीमान्, ललितायै → ललिता).", False),
    ("3. Every name was checked against an independent text of the same hymn where one exists: the verse (stotra) form, the "
     "Mahābhārata critical edition (BORI, via GRETIL, Göttingen) for the Viṣṇu and Śiva Sahasranāmas, the 1927 Śaṅkara-bhāṣya "
     "translation (R. A. Sastry) for Viṣṇu, and Bhāskararāya's commentary for Lalitā.", False),
    ("4. Every name was looked up in the Monier-Williams (1899) and Apte (1890) Sanskrit-English dictionaries (Cologne Digital Sanskrit Dictionaries). "
     "Long compound names are often not dictionary headwords; then the final member of the compound is shown.", False),
    ("5. A name that occurs in several different lists counts each list as a separate attestation.", False),
    ("Status: Verified = 3 or more independent sources; Confirmed = 2; Single source = only one list (use with care).", False),
    ("", False),
    ("SPELLING", True),
    ("IAST is the scholarly transliteration (exact). 'English' is the usual spelling in Indian name books: ā→a, ī→i, ū→u, ṛ→ri, ś/ṣ→sh, "
     "c→ch, ch→chh, ṭ/ḍ/ṇ→t/d/n, anusvāra→n/m, final visarga dropped.", False),
    ("'Short form' drops the final short -a as in Hindi usage (Keshava → Keshav, Govinda → Govind). It is offered only for masculine names "
     "where that is customary (not after clusters like -shna, -tra, -rya: Krishna, Mitra, Surya keep the -a).", False),
    ("'Other spellings' lists common alternatives (Siva/Shiva, Laxmi/Lakshmi, Gyan/Jnana, Sachidananda/Sachchidananda) – useful for numerology.", False),
    ("", False),
    ("CAUTIONS", True),
    ("• Every name here is a name of a deity, but some describe fierce aspects (destroyer of demons, etc.). Read the meaning before choosing.", False),
    ("• Lists from Sanskrit Wikisource (Āñjaneya, Veṅkaṭeśvara, Gāyatrī, Lakṣmī-Nṛsiṃha) are lower in editorial quality; their names are marked "
     "Verified only when other sources agree.", False),
    ("• Lalitā Sahasranāma: 994 of the 1000 names were separated automatically; a few pairs of names are still printed together in the source edition.", False),
    ("• Meanings are the first relevant dictionary sense, shortened. For a final choice, read the full entry or a commentary.", False),
]
for text, bold in lines:
    readme.append([text]); readme.cell(readme.max_row, 1).font = Font(bold=bold, size=13 if bold else 11)
    readme.cell(readme.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")
readme.column_dimensions["A"].width = 150

W = {"Found in (list #number)": 60, "Sources confirming": 60, "Meaning (Monier-Williams / Apte)": 60, "Deities": 28}
sheet(wb, "Baby-name shortlist", sorted(shortlist, key=lambda m: (m["Gender"], m["English"].lower())), W)
sheet(wb, "Master list", master, W)
sheet(wb, "All entries", entries, {"As printed (nāmāvali)": 34, "Comparison texts available": 50, "Confirmed in texts": 50})
sheet(wb, "Sources", src_rows, {"Scriptural source (colophon)": 60, "Cross-checked against": 60, "File": 50})

books = [
    OrderedDict([("Title", "Vishnu Sahasranama with the Bhāṣya of Śaṅkarācārya, tr. R. Ananthakrishna Sastry"),
                 ("Year", 1927), ("Publisher", "Theosophical Publishing House, Adyar"), ("Status", "Public domain – downloaded"),
                 ("File / where to get", "sources/books/Vishnu_Sahasranama_Sankara_Bhashya_tr_R_Ananthakrishna_Sastry_1927.pdf"),
                 ("Use", "Meaning of every Viṣṇu name (Śaṅkara's explanation); used to cross-check the names")]),
    OrderedDict([("Title", "Lalitā Sahasranāma with Bhāskararāya's commentary, tr. R. Ananthakrishna Sastry (2nd ed.)"),
                 ("Year", 1925), ("Publisher", "Theosophical Publishing House, Adyar"), ("Status", "Public domain – downloaded"),
                 ("File / where to get", "sources/books/Lalita_Sahasranama_Bhaskararaya_tr_R_Ananthakrishna_Sastry_1925.pdf"),
                 ("Use", "Meaning of every Lalitā name (scan only – its OCR text is unusable)")]),
    OrderedDict([("Title", "Nāmāvali-mañjarī (compiled book of all StotraSamhita nāmāvalis)"),
                 ("Year", 2026), ("Publisher", "StotraSamhita project"), ("Status", "Free – downloaded"),
                 ("File / where to get", "sources/stotrasamhita/namavali-manjari/nAmA.pdf"), ("Use", "Printable Devanāgarī book of the lists used here")]),
    OrderedDict([("Title", "Sunāma: Beautiful Sanskrit Names – Nityānanda Miśra"),
                 ("Year", "—"), ("Publisher", "Bloomsbury India"), ("Status", "Copyrighted – NOT downloaded; buy or borrow"),
                 ("File / where to get", "Bloomsbury India / major booksellers"),
                 ("Use", "The most scholarly Sanskrit baby-name book: every name with grammar, gender and source (author is a Sanskrit scholar)")]),
    OrderedDict([("Title", "The Penguin Book of Hindu Names (and … for Boys / for Girls) – Maneka Gandhi"),
                 ("Year", "1992–2004"), ("Publisher", "Penguin / Viking"), ("Status", "Copyrighted – NOT downloaded"),
                 ("File / where to get", "Penguin India; library copies on archive.org (borrow only)"),
                 ("Use", "Large general list of Hindu names with meanings")]),
    OrderedDict([("Title", "Monier-Williams Sanskrit-English Dictionary"),
                 ("Year", 1899), ("Publisher", "Oxford, Clarendon Press (digital: Cologne University)"), ("Status", "Public domain data (CC BY-SA 4.0) – downloaded"),
                 ("File / where to get", "sources/cologne/mw.txt"), ("Use", "Spelling and meaning check for every name")]),
    OrderedDict([("Title", "The Practical Sanskrit-English Dictionary – V. S. Apte"),
                 ("Year", 1890), ("Publisher", "Poona (digital: Cologne University)"), ("Status", "Public domain data (CC BY-SA 4.0) – downloaded"),
                 ("File / where to get", "sources/cologne/ap90.txt"), ("Use", "Second dictionary check")]),
]
sheet(wb, "Books", books, {"Title": 70, "File / where to get": 70, "Use": 80}, freeze="A2")

out = os.path.join(ROOT, "Divine_Names_Master.xlsx")
wb.save(out)
for name, rows in [("divine_names_master.csv", master), ("baby_name_shortlist.csv", shortlist), ("all_entries.csv", entries)]:
    with open(os.path.join(ROOT, name), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("entries", len(data), "| unique", len(master), "| verified", verified, "| confirmed", confirmed,
      "| single", len(master) - verified - confirmed, "| shortlist", len(shortlist),
      "| shortlist M/F", sum(m['Gender'] == 'M' for m in shortlist), sum(m['Gender'] == 'F' for m in shortlist))
