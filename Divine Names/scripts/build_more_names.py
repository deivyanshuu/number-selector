"""More names in real use, with every spelling people actually write, for the Name finder (data/names-more.json).

The directory (data/directory.json) keeps about 31,500 names, chosen with meanings and filters. This file adds the
spellings and names that real people carry today, counted by gender, so the finder can:
  - offer every name in real use, not only the ones with a recorded meaning;
  - know which spellings families really write (Abhishek, not Abhisheka) and which gender uses a spelling
    (Anila is a girl's name, so it is never offered to a boy);
  - try many more real spellings of a name when it has to land on a master number.

Sources (all aggregate counts, nothing about any person; raw files stay out of git in Divine Names/sources/):
  us_ssa/babynames.rda             USA, Social Security Administration baby names 1880-2017, every name given to
                                   5+ babies in a year (R package "babynames" by Hadley Wickham, CC0)
  uk_babynames/ukbabynames.rda     England & Wales 1996-2020, Scotland 1974-2020, Northern Ireland 1997-2020
                                   (R package "ukbabynames", CC0; data from ONS, NRS and NISRA, Open Government Licence)
  india_rolls_12/in_rolls_state_year_fn_naampy.csv.gz
                                   India: electoral-roll first names of 12 states and territories (Andhra Pradesh,
                                   the North East, Goa, Jammu & Kashmir, Puducherry, the islands, Dadra, Daman),
                                   from the naampy package 0.2.0 (MIT; data CC0, Harvard Dataverse)
  india_rolls/in_rolls_state_year_fn_naampy_x100.csv.gz   (optional, the full 31-state table, if present: used
                                   instead of the 12-state one)
  india_rolls/in_rolls_state_year_native_fn_naampy_x10_en.csv.gz   (optional: the states whose rolls are printed
                                   only in their own script, such as Tamil Nadu, West Bengal and Telangana, in English
                                   letters; only states the table above lacks are added)
  Both optional files: https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/WZGJBM (CC0)

Output: data/names-more.json and data/names-more.js
  {"v": 1, "about": {...}, "cols": [...], "rows": [[spelling, inF, inM, usF, usM, ukF, ukM, recent, comm, key], ...]}
  recent: share (0-100) of the babies / people born since 2000 (abroad) or 1985 (India); comm: community letters
  guessed for a spelling the directory doesn't have; key: a sound key that joins spellings of one name.

Run:  python -I "Divine Names/scripts/build_more_names.py"   (needs pyreadr: python -m pip install pyreadr)
"""
import csv
import gzip
import json
import math
import os
import re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "Divine Names", "sources")
DATA = os.path.join(ROOT, "data")

# counts per spelling (lower case): [inF, inM, usF, usM, ukF, ukM], and births since the cut-off year
CNT = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
REC, ALL = Counter(), Counter()
NAME_RX = re.compile(r"[a-z]{2,14}")


def add(name, col, n, recent):
    k = name.strip().lower()
    if not NAME_RX.fullmatch(k):
        return
    CNT[k][col] += n
    ALL[k] += n
    if recent:
        REC[k] += n


# ---------------------------------------------------------------- USA and UK (R data files)
import pyreadr  # noqa: E402

us = os.path.join(SRC, "us_ssa", "babynames.rda")
if os.path.exists(us):
    df = list(pyreadr.read_r(us).values())[0]
    for y, s, name, n in zip(df["year"], df["sex"], df["name"], df["n"]):
        add(name, 2 if s == "F" else 3, int(n), y >= 2000)
    print("USA:", len(df), "rows")
uk = os.path.join(SRC, "uk_babynames", "ukbabynames.rda")
if os.path.exists(uk):
    df = list(pyreadr.read_r(uk).values())[0]
    for y, s, name, n in zip(df["year"], df["sex"], df["name"], df["n"]):
        if n != n:   # NaN
            continue
        add(name, 4 if s == "F" else 5, int(n), y >= 2000)
    print("UK:", len(df), "rows")

# ---------------------------------------------------------------- India (electoral rolls, aggregate)
full = os.path.join(SRC, "india_rolls", "in_rolls_state_year_fn_naampy_x100.csv.gz")
part = os.path.join(SRC, "india_rolls_12", "in_rolls_state_year_fn_naampy.csv.gz")
# English spellings of the states whose rolls are printed only in their own script (Tamil Nadu, West Bengal,
# Telangana and others): naampy's "x10_en" table on Harvard Dataverse, doi:10.7910/DVN/WZGJBM, CC0.
native_en = os.path.join(SRC, "india_rolls", "in_rolls_state_year_native_fn_naampy_x10_en.csv.gz")
roll = full if os.path.exists(full) else part
IN_STATES = Counter()


def read_rolls(path, skip_states=()):
    """Add one aggregate roll table (state, birth year, first name, female and male counts). Columns are found by
    name, so the English and native tables both work. States in skip_states are left out (already counted)."""
    seen = set()
    with gzip.open(path, "rt", encoding="utf-8") as f:
        r = csv.reader(f)
        head = [h.strip().lower() for h in next(r)]

        def col(*want, avoid=()):
            for w in want:
                for i, h in enumerate(head):
                    if w in h and not any(a in h for a in avoid):
                        return i
            raise SystemExit(path + ": no column like " + "/".join(want) + " in " + ",".join(head))
        iS, iY = col("state"), col("birth_year", "year")
        iN = col("first_name_en", "fn_en", "name_en", "english", "first_name", avoid=("native",))
        iF, iM = col("n_female", "female", avoid=("prop",)), col("n_male", "male", avoid=("female", "prop"))
        for row in r:
            if len(row) <= max(iS, iY, iN, iF, iM):
                continue
            state = row[iS].strip()
            if state in skip_states:
                continue
            seen.add(state)
            name = row[iN].strip()
            if not name or not re.fullmatch(r"[A-Za-z]+", name):
                continue          # only one-word names in Latin letters
            try:
                nf, nm = int(float(row[iF] or 0)), int(float(row[iM] or 0))
            except ValueError:
                continue
            try:
                rec = float(row[iY]) >= 1985
            except ValueError:
                rec = False
            add(name, 0, nf, rec)
            add(name, 1, nm, False)
            if rec:
                REC[name.lower()] += nm
            IN_STATES[state] += nf + nm
    return seen


# The 16 states whose rolls are printed in their own script were turned into Latin letters by machine in the x100
# table: Sangeeta is "Samgeethaa", Pankaj "Pamkaj", Mangilal "Maamgeelaal". Families never write those. The x10_en
# table spells 10 of these states the way people do (Sangeeta, Pankaj, Shankar), so it replaces x100 for them. The
# other machine-spelt states only add people to spellings already known from a clean source, after undoing the
# machine's habits (m before k or g is n, a final aa is a, a final ee is i): they never bring in a spelling of their own.
MACHINE = {"assam", "bihar", "chandigarh", "gujarat", "haryana", "himachal", "jharkhand", "karnataka", "maharastra",
           "mp", "odisha", "punjab", "rajasthan", "tripura", "up", "uttarakhand"}


def unmachine(k):
    k = re.sub(r"(?<=.)m(?=[kg])", "n", k)
    k = re.sub(r"aa$", "a", k)
    return re.sub(r"ee$", "i", k)


if os.path.exists(roll):
    if roll == full and os.path.exists(native_en):
        clean = read_rolls(native_en)
        print("India rolls, English spellings of native-script states:", ", ".join(sorted(clean)))
        have = read_rolls(roll, skip_states=MACHINE) | clean
        print("India rolls:", os.path.basename(roll), len(have), "states with real spellings")
        late = Counter()           # (state, spelling, female?, recent?) -> people, for the machine-spelt rest
        with gzip.open(roll, "rt", encoding="utf-8") as f:
            r = csv.reader(f)
            next(r)
            for state, year, name, nf, nm, *_ in r:
                if state not in MACHINE or state in clean:
                    continue
                try:
                    rec = float(year) >= 1985
                except ValueError:
                    rec = False
                k = unmachine(name.strip().lower())
                late[(state, k, 0, rec)] += int(nf)
                late[(state, k, 1, rec)] += int(nm)
        used = Counter()
        for (state, k, col, rec), n in late.items():
            if n and k in CNT and (CNT[k][0] + CNT[k][1] + CNT[k][2] + CNT[k][3] + CNT[k][4] + CNT[k][5]) > 0:
                add(k, col, n, rec and col == 0)
                if rec and col == 1:
                    REC[k] += n
                IN_STATES[state] += n
                used[state] += n
        print("India rolls, machine-spelt states, people matched to known spellings:",
              ", ".join("%s %d" % t for t in sorted(used.items())))
    else:
        have = read_rolls(roll)
        more = set()
        if os.path.exists(native_en):
            more = read_rolls(native_en, skip_states=have)
        print("India rolls:", os.path.basename(roll), len(have), "states")
    for st, n in sorted(IN_STATES.items(), key=lambda t: -t[1]):
        print("   %-32s %12d people" % (st, n))

# ---------------------------------------------------------------- what counts as a name in use
RUDE = re.compile(r"fuck|shit|cunt|porn|nazi|hitler|slut|whore|piss|sex|bitch|bastard|satan|lucifer|devil|"
                  r"cocaine|heroin|weed|vodka|whisk|beer|gun|bomb|kill|^ass|ass$|^dick|^cock|^poo|^pee|^fart|unknown|^baby")
NOT_NAMES = {"allah", "allahu", "muslim", "islam", "quran", "god", "jesus", "christ", "hindu", "sikh", "khalsa", "guru",
             "rabbi", "imam", "mullah", "lord", "saint", "prophet", "yhwh", "jehovah", "yahweh", "satan", "lucifer",
             "devi", "kumar", "kumari", "bai", "ben", "singh", "kaur", "begum", "khatun", "bibi", "rao", "reddy", "naidu",
             "prasad", "bahadur", "lal", "ram", "das", "nath", "chand", "babu", "bhai", "mohd", "md", "sk", "khan", "shah",
             "sheikh", "shaikh", "syed", "smt", "shri", "sri", "late", "mrs", "mr", "miss", "master", "nil", "none", "name",
             "male", "female", "boy", "girl", "infant", "unnamed", "son", "daughter", "twin", "na"}
# compound first names in the Indian rolls that are two names run together, or a name with a title
TWO = re.compile(r"(devi|kumari|kumar|bai|ben|bibi|begum|khatun|khatoon|singh|kaur|prasad|bahadur|mohammad|mohammed|ahmed)$|"
                 r"^(mohd|md|sk|smt|shri|late)")
MIN = {"in": 300, "us": 50, "uk": 20}   # India 300: the 31-state table has many one-off spellings; keeps the file near 6 MB


def plausible(k):
    if k in NOT_NAMES or RUDE.search(k) or not re.search(r"[aeiouy]", k):
        return False
    if re.search(r"(.)\1\1", k) or re.search(r"[^aeiouy]{4}", k):
        return False
    return 2 <= len(k) <= 13


def syl(k):
    return len(re.findall(r"[aeiouy]+", k))


def skey(s):
    """sound key: spellings of one name share it (Puja = Pooja, Lakshmi = Laxmi, Vivaan = Vivan, Aryan = Aaryan,
    Mohammed = Muhammad stays apart from Mahmud). The final vowel stays: Ankit is not Ankita."""
    k = s.lower().replace("x", "ksh").replace("w", "v").replace("z", "j").replace("ph", "f").replace("q", "k")
    k = re.sub(r"ck", "k", k)
    k = re.sub(r"(?<=.)y(?=[^aeiou]|$)", "i", k)          # Vinay keeps its y at the start; Sanjay ends in i-sound
    k = k.replace("ee", "i").replace("oo", "u").replace("ou", "u").replace("ai", "e")
    k = re.sub(r"(.)\1+", r"\1", k)
    k = re.sub(r"(?<=[^aeiou])h", "", k)
    k = re.sub(r"(?<=[^aeiou])r$", "ra", k)
    return k


# ---------------------------------------------------------------- surnames written in the first-name box
# Some rolls put the surname where the first name goes (Gupta, Mishra, Thakur, Gaddala). A spelling found at least
# as often as a surname as it is as a first name in India, rare abroad and not a name in the directory, is a surname
# and stays out of the first-name list. Surname counts: lastname_langs_india (instate, Harvard Dataverse
# doi:10.7910/DVN/ZXMVTJ, CC0), which covers about a third of the rolls, so its counts are taken three times.
LN_FILE = os.path.join(SRC, "india_surnames", "lastname_langs_india.csv")
SURNAME_SP = set()
if os.path.exists(LN_FILE):
    dir_sp = set()
    for rec in json.load(open(os.path.join(DATA, "directory.json"), encoding="utf-8")):
        dir_sp.update(v.lower() for v in str(rec[1]).split("|"))
    LN = {}
    with open(LN_FILE, encoding="utf-8") as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            try:
                LN[row[0].strip().lower()] = sum(float(x) for x in row[1:])
            except ValueError:
                pass
    for k, c in CNT.items():
        fi, ab = c[0] + c[1], c[2] + c[3] + c[4] + c[5]
        if fi and ab < 200 and k not in dir_sp and 3 * LN.get(k, 0) >= fi:
            SURNAME_SP.add(k)
    print("surnames taken out of the first-name list:", len(SURNAME_SP))

rows = []
kept = Counter()
for k, c in CNT.items():
    inT, usT, ukT = c[0] + c[1], c[2] + c[3], c[4] + c[5]
    if inT < MIN["in"] and usT < MIN["us"] and ukT < MIN["uk"]:
        continue
    if not plausible(k) or k in SURNAME_SP:
        continue
    if inT >= MIN["in"] and usT < MIN["us"] and ukT < MIN["uk"] and TWO.search(k) and len(k) > 6:
        continue
    rec = round(100 * REC[k] / ALL[k]) if ALL[k] else 0
    rows.append([k.capitalize()] + c + [rec, "", skey(k)])
    kept["in"] += inT >= MIN["in"]
    kept["us"] += usT >= MIN["us"]
    kept["uk"] += ukT >= MIN["uk"]

# ---------------------------------------------------------------- community of a spelling the directory doesn't hold
# a small naive Bayes on letter triples, learnt from the directory's own names (as build_directory.py does)
DIR = json.load(open(os.path.join(DATA, "directory.json"), encoding="utf-8"))
in_dir = {(s.lower(), r[2]) for r in DIR for s in r[1].split("|")}
NB_CLS = {"h": "h", "m": "m", "s": "s", "w": "w", "c": "w", "e": "w"}
cnt, tot, docs = defaultdict(Counter), Counter(), Counter()


def tri(w):
    w = "^" + w.lower() + "$"
    return [w[i:i + 3] for i in range(len(w) - 2)]


for r in DIR:
    cl = {NB_CLS[x] for x in r[3] if x in NB_CLS}
    if len(cl) != 1 or "P" not in r[5]:
        continue
    cl = cl.pop()
    docs[cl] += 1
    for s in r[1].split("|")[:2]:
        for t in tri(s):
            cnt[cl][t] += 1
            tot[cl] += 1
V = len({t for c in cnt.values() for t in c})


def guess(w):
    sc = {}
    for cl in docs:
        lp = math.log(docs[cl] / sum(docs.values()))
        for t in tri(w):
            lp += math.log((cnt[cl][t] + 1) / (tot[cl] + V))
        sc[cl] = lp
    best = max(sc, key=sc.get)
    z = sum(math.exp(v - sc[best]) for v in sc.values())
    return best, 1 / z


MUSLIM = re.compile(r"(uddin|ullah|unnisa|^abdu|^moham|^muham|^syed|^sayy|^ahmad|^ahmed|^hus|^has[ae]n|^fatim|^ayesh|^zain|"
                    r"^zub|^zul|^yus|^ibrah|^ism|^imran|^irfan|^asif|^arif|^nas|^naz|^raz|^rehm|^rahm|^salm|^sham|^shab|^sult|"
                    r"^tahir|^tariq|^umar|^omar|^usm|^yas[im]|^zak|^zar|^zeh|^fai[zs]|^far[hi]|^moin|^mohsin|^mujt|^must|^khal|^khad)")
SIKH = re.compile(r"(preet|jot|deep|leen|jeet|inder|winder|meet|noor|kirat|bir)$")
for row in rows:
    k, inT, usT, ukT = row[0].lower(), row[1] + row[2], row[3] + row[4], row[5] + row[6]
    g = "F" if row[1] + row[3] + row[5] >= row[2] + row[4] + row[6] else "M"
    if (k, g) in in_dir:
        continue   # the directory's record says which community
    cl, p = guess(k)
    comm = ""
    if MUSLIM.search(k):
        comm = "m"
    elif SIKH.search(k) and (inT or cl in ("s", "h")):
        comm = "sh"
    elif cl in ("h", "m", "s") and p >= 0.9:
        comm = {"h": "h", "m": "m", "s": "sh"}[cl]
    elif inT >= MIN["in"] and usT < MIN["us"] and ukT < MIN["uk"]:
        comm = "i" if cl == "w" or p < 0.9 else {"h": "h", "m": "m", "s": "sh"}[cl]
    else:
        comm = "cw"
    row[8] = comm

rows.sort(key=lambda r: r[0])
about = {
    "built": "2026-12-14",
    "sources": {
        "us": "USA: Social Security Administration baby names 1880-2017 (R package babynames, CC0)",
        "uk": "UK: England & Wales 1996-2020, Scotland 1974-2020, Northern Ireland 1997-2020 (R package ukbabynames, CC0; ONS, NRS, NISRA under the Open Government Licence)",
        "in": "India: electoral-roll first-name counts (naampy, " + str(len(IN_STATES)) + " states and territories"
              + (", Hindi-belt states in English spellings from the x10_en table" if roll == full and os.path.exists(native_en) else "") + "; CC0)",
    },
    "min": MIN,
}
out = {"v": 1, "about": about, "cols": ["spelling", "inF", "inM", "usF", "usM", "ukF", "ukM", "recent", "comm", "key"], "rows": rows}
js = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(DATA, "names-more.json"), "w", encoding="utf-8").write(js)
open(os.path.join(DATA, "names-more.js"), "w", encoding="utf-8").write(
    'window.NAMEDATA=window.NAMEDATA||{};window.NAMEDATA["names-more"]=' + js + ";\n")
print("spellings kept:", len(rows), dict(kept), "size", round(len(js) / 1e6, 2), "MB")
