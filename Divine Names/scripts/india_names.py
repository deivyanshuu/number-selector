"""First names used in India, from the naampy electoral-roll table (Harvard Dataverse doi:10.7910/DVN/WZGJBM, CC0).

The table counts people per state, birth year and first name. Only these aggregate counts are used; nothing about
any person is kept. Rolls of some states were romanised by machine from Devanagari and other scripts (Poojaa,
Surendr, Phoolachamd, Lakshmee, Simh), others were typed in English (Pooja, Surendra, Lakshmi). Spellings of one
name are joined under a sound key, their counts added, and the name is shown in the spelling the English-typed
states use; a name only machine-romanised gets a tidied spelling (Surendr -> Surendra).

Surnames, honorifics and two names run together (Sukalidevi, Safeerali, Kondalarao) are left out. Surnames are
recognised with labels of Indian people on Wikidata (sources/wikidata_in/labels_*.csv): a word that ends those
labels far more often than it starts them is a surname.

Input:  sources/india_rolls/in_rolls_state_year_fn_naampy_x100.csv.gz
Output: work/india_clean.json   [[display, [spellings], F, M, recent, {region: share}, [top states], west_only], ...]
"""
import csv, glob, gzip, json, os, re
from collections import Counter, defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRC = os.path.join(ROOT, "sources", "india_rolls", "in_rolls_state_year_fn_naampy_x100.csv.gz")
OUT = os.path.join(ROOT, "work", "india_clean.json")

# states whose rolls were typed in English (very few machine forms such as -ee, -aa, amd, simh)
NATURAL = {"arunachal", "mizoram", "sikkim", "goa", "manipur", "andhra", "kerala", "nagaland", "puducherry", "jk",
           "delhi", "andaman", "daman", "meghalaya", "dadra"}
REGION = {"jk": "N", "himachal": "N", "punjab": "N", "chandigarh": "N", "haryana": "N", "delhi": "N",
          "uttarakhand": "N", "up": "N", "rajasthan": "N", "mp": "C", "bihar": "E", "jharkhand": "E", "odisha": "E",
          "assam": "X", "arunachal": "X", "manipur": "X", "meghalaya": "X", "mizoram": "X", "nagaland": "X",
          "sikkim": "X", "tripura": "X", "gujarat": "W", "maharastra": "W", "goa": "W", "dadra": "W", "daman": "W",
          "andhra": "S", "karnataka": "S", "kerala": "S", "puducherry": "S", "andaman": "I"}
STATE_LAB = {"jk": "Jammu & Kashmir", "himachal": "Himachal", "punjab": "Punjab", "chandigarh": "Chandigarh",
             "haryana": "Haryana", "delhi": "Delhi", "uttarakhand": "Uttarakhand", "up": "Uttar Pradesh",
             "rajasthan": "Rajasthan", "mp": "Madhya Pradesh", "bihar": "Bihar", "jharkhand": "Jharkhand",
             "odisha": "Odisha", "assam": "Assam", "arunachal": "Arunachal", "manipur": "Manipur",
             "meghalaya": "Meghalaya", "mizoram": "Mizoram", "nagaland": "Nagaland", "sikkim": "Sikkim",
             "tripura": "Tripura", "gujarat": "Gujarat", "maharastra": "Maharashtra", "goa": "Goa",
             "dadra": "Dadra & Nagar Haveli", "daman": "Daman & Diu", "andhra": "Andhra Pradesh",
             "karnataka": "Karnataka", "kerala": "Kerala", "puducherry": "Puducherry", "andaman": "Andaman & Nicobar"}


def ikey(s, strong=True):
    """sound key: Poojaa = Pooja = Puja, Lakshmee = Laxmi = Lakshmi, Surendr = Surendra, Simh = Singh.
    strong: machine romanisation writes o as oo (Vinood = Vinod) and adds the inherent a inside compounds
    (Ranaveer = Ranveer, Amarapaal = Amarpal), so o/u are one vowel and an a inside the name is ignored"""
    k = s.lower().replace("x", "ksh").replace("w", "v").replace("z", "j").replace("ph", "f").replace("q", "k")
    k = re.sub(r"mh$", "ngh", k)
    k = re.sub(r"m(?=[dgkj])", "n", k)
    k = k.replace("ee", "i").replace("oo", "u")
    k = re.sub(r"(.)\1+", r"\1", k)
    k = re.sub(r"(?<=[^aeiou])h", "", k)
    k = re.sub(r"(?<=[^aeiou])r$", "ra", k)   # Surendr = Surendra; the final vowel is kept: Sushil is not Sushila
    if strong:
        k = k.replace("o", "u")
        k = re.sub(r"(?<=.)a(?=.)", "", k)
        k = re.sub(r"(.)+", r"", k)
    return k


def demachine(s):
    """a tidy spelling for a name only seen machine-romanised"""
    s = re.sub(r"mh$", "ngh", s)
    s = re.sub(r"m(?=[dgkj])", "n", s)
    s = re.sub(r"ee$", "i", s)
    s = re.sub(r"(?<=.)aa", "a", s)
    s = re.sub(r"aa$", "a", s)
    s = re.sub(r"(?<=[^aeiou])r$", "ra", s)
    return s


# ---------------------------------------------------------------- read the table
F, M, REC, NAT = Counter(), Counter(), Counter(), Counter()
ST = defaultdict(Counter)
STOT = Counter()
with gzip.open(SRC, "rt", encoding="utf-8") as f:
    r = csv.reader(f)
    next(r)
    for state, year, name, nf, nm, nt, _ in r:
        if not re.fullmatch(r"[a-z]{3,16}", name):
            continue
        a, b = int(nf), int(nm)
        F[name] += a
        M[name] += b
        ST[name][state] += a + b
        STOT[state] += a + b
        if state in NATURAL:
            NAT[name] += a + b
        try:
            if float(year) >= 1980:
                REC[name] += a + b
        except ValueError:
            pass
GRAND = sum(STOT.values())
RTOT = Counter()
for st, c in STOT.items():
    RTOT[REGION.get(st, "?")] += c

# ---------------------------------------------------------------- surnames, from labels of Indian people on Wikidata
first_tok, last_tok = Counter(), Counter()
for fn in glob.glob(os.path.join(ROOT, "sources", "wikidata_in", "labels_*.csv")):
    for row in csv.reader(open(fn, encoding="utf-8")):
        if not row or row[0] == "l":
            continue
        toks = [t for t in re.split(r"[\s\-]+", row[0].lower()) if re.fullmatch(r"[a-z]{3,}", t)]
        if len(toks) >= 2:
            first_tok[ikey(toks[0])] += 1
            last_tok[ikey(toks[-1])] += 1
SURNAME = {k for k, c in last_tok.items() if c >= 4 and c > 2 * first_tok[k]}

# words that never stand alone as a first name, and second parts that show two names were run together
TITLES = ("mohammad", "mohammed", "muhammad", "mohd", "md", "sk", "syed", "sri", "shri", "shree", "smt", "kumari",
          "dr", "mst", "sheikh", "shaikh", "late", "baby", "master", "miss", "mrs", "mr")
PARTS = ("devi", "devee", "kumar", "kumaar", "kumari", "kumaree", "bai", "baaee", "baee", "ben", "bahen", "singh",
         "simh", "simg", "sinh", "kaur", "kour", "begum", "begam", "khatun", "khatoon", "bibi", "beebee", "rao",
         "raav", "reddy", "naidu", "ahmed", "ahamad", "ahmad", "hussain", "husain", "bahadur",
         "bahaadur", "prasad", "prasaad", "khan", "mohammad")
PART_KEYS = {ikey(p, False) for p in PARTS}
TITLE_KEYS = {ikey(t, False) for t in TITLES}
NOT_ALONE = {"devi", "kumar", "kumari", "bai", "ben", "singh", "kaur", "begum", "khatun", "bibi", "rao", "reddy",
             "naidu", "prasad", "bahadur", "lal", "ram", "das", "nath", "chand", "babu", "bhai", "mohd", "khan", "shah", "sheikh", "syed", "shaikh", "baby", "kumaar", "kumaree",
             "devee", "simh", "kour", "sahab", "saheb", "ji", "jee", "unknown", "nil", "none", "name"}
NOT_ALONE_K = {ikey(x) for x in NOT_ALONE}
RUDE = re.compile(r"fuck|shit|cunt|porn|slut|whore|bitch|bastard|chutiy|chutia|madarc|bhosad|gand(?!h)|lund|randi|"
                  r"harami|kutta|kutti|kamina|saala|saali|chod")


# the two-consonant starts Indian names have (Bhavya, Shreya, Kshitij, Mrinal, Vrinda, Jnana, Tsering, Ngawang)
ONSETS = re.compile(r"([bcdgjkpstz]h|[bcdfgkpstv]r|[bcfgkps]l|[bdgkmnpstvshlj]y|[dkstjgh]w|[sdtjk]v|s[mnptkc]|"
                    r"[mn]r|gn|jn|kn|ks|ts|dz|ng|hr|hm|kw)")


def run_together(n):
    k = ikey(n, False)
    for p in PART_KEYS:
        if k.endswith(p) and len(k) - len(p) >= 3 and k != p:
            return True
    for t in TITLE_KEYS:
        if k.startswith(t) and len(k) - len(t) >= 3:
            return True
    return False


def syllables(s):
    s = re.sub(r"y(?=[aeiou])", "Y", s.lower())
    return max(1, len(re.findall(r"[aeiouy]+", s)))


# ---------------------------------------------------------------- group spellings of one name
groups = defaultdict(list)
for n in F.keys() | M.keys():
    groups[ikey(n)].append(n)

out = []
dropped = Counter()
for k, names in groups.items():
    tf = sum(F[n] for n in names)
    tm = sum(M[n] for n in names)
    tot = tf + tm
    if tot < 100:
        dropped["fewer than 100 people"] += 1
        continue
    if k in NOT_ALONE_K or ikey(k, False) in TITLE_KEYS:
        dropped["title or second part"] += 1
        continue
    if k in SURNAME:
        dropped["surname"] += 1
        continue
    nat = sorted(names, key=lambda n: (-NAT[n], -(F[n] + M[n])))
    best = nat[0]
    # a name must also be typed in English somewhere (Delhi, the South, the North East, Goa, the islands):
    # names seen only machine-romanised cannot be spelt back reliably (Moohanan, Kyoothi)
    if NAT[best] < (20 if tot >= 2000 else 50 if tot >= 200 else 80):
        dropped["only machine-romanised"] += 1
        continue
    disp = best
    # other spellings: typed in English by enough people, and starting the way Indian names start (not Vwirendra)
    sps = [n for n in nat if NAT[n] >= 30 and NAT[n] * 20 >= NAT[best]
           and not (re.match(r"[^aeiou][^aeiou]", n) and not ONSETS.match(n))][:5]
    if ikey(disp) != k:
        dropped["spelling does not settle"] += 1
        continue
    # a rare spelling one letter away from a much commoner name is a typing slip (Smohamed, Kmallikarjuna, Eabar)
    near = [disp[:i] + disp[i + 1:] for i in range(len(disp))]
    vow = [disp[:i] + v + disp[i + 1:] for i in range(len(disp)) if disp[i] in "aeiou" for v in "aeiou" if v != disp[i]]
    sub = [disp[:i] + v + disp[i + 1:] for i in range(len(disp)) for v in "abcdefghijklmnopqrstuvwxyz" if v != disp[i]]
    if tot < 5000 and (any(F[x] + M[x] >= 10 * tot for x in near + vow) or any(F[x] + M[x] >= 30 * tot for x in sub)):
        dropped["typing slip"] += 1
        continue
    if run_together(disp):
        dropped["two names run together"] += 1
        continue
    # a first sound no Indian language starts with (Wnaushad, Eayum: typing slips)
    if (re.match(r"[^aeiou][^aeiou]", disp) and not re.match(ONSETS, disp)) or re.match(r"ea[^aeiou]|eu", disp):
        dropped["not sayable"] += 1
        continue
    if (RUDE.search(disp) or not re.search(r"[aeiouy]", disp) or re.search(r"(.)\1\1", disp)
            or re.search(r"[^aeiouy]{5}", disp) or not 2 <= syllables(disp) <= 5 or len(disp) > 14):
        dropped["not sayable"] += 1
        continue
    # regions where the name is used more than India as a whole would suggest
    rc = Counter()
    sc = Counter()
    for n in names:
        for st, c in ST[n].items():
            rc[REGION.get(st, "?")] += c
            sc[st] += c
    over = {rg: round((c / tot) / (RTOT[rg] / GRAND), 2) for rg, c in rc.items() if rg != "?" and RTOT[rg]}
    regions = {rg: v for rg, v in sorted(over.items(), key=lambda kv: -kv[1]) if v >= 1.5}
    top_states = [STATE_LAB.get(st, st) for st, c in sc.most_common(3) if c * 10 >= tot]
    # Maharashtra and Gujarat rolls often hold the surname where the first name should be (Bhendekar, Rupani):
    # a name used almost only there is kept only when it is a known name (decided in build_directory.py)
    west_only = (sc["maharastra"] + sc["gujarat"]) >= 0.6 * tot and sum(NAT[n] for n in names) < 0.1 * tot
    rec = sum(REC[n] for n in names)
    out.append([disp.capitalize(), [s.capitalize() for s in dict.fromkeys([disp] + sps)], tf, tm, rec, regions,
                top_states, 1 if west_only else 0])
out.sort(key=lambda x: -(x[2] + x[3]))
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "names kept;", dict(dropped), "; surnames known:", len(SURNAME))
