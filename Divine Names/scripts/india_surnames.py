"""Surnames used across India, from the instate surname table (2017 electoral rolls; Assam and Lakshadweep 2026).

The table (instate_unique_ln_state_prop_v2.parquet, from the Hugging Face repo gojiberries/instate, pinned
revision 0d93fe97…, SHA-256 9effc36c…) holds, for each surname string, how many times it occurs in the rolls and
its share in each state. Only these aggregate counts are used; nothing about any person is kept.

Cleaning, as for the first names (india_names.py):
- spellings said the same (Thakur / Thaakoor, Pawar / Pavar) are one surname; the shown spelling is the one most
  used in the states whose rolls were typed in English, so machine-romanised forms (Thaakoor, Soolamkee) are not
  shown, and a surname never typed in English anywhere is left out
- titles and words that are not surnames (Devi, Kumari, Begam, Khatun, Bibi, Md) are left out
- first names standing where the surname should be (Ramesh, Renuka, Harinath: a father's name in the South) are
  left out when the name is used as a first name at least 0.6 times as often as it is found as a surname
- a machine form next to a much commoner surname is folded into it (Sing → Singh, Mandala → Mandal)
- in the South a father's given name stands where the surname would be (Sriram, Dinakaran): a surname used
  mostly in the South that is a personal name in the name directory is left out
- regions: where the surname is used 1.5 times more than India as a whole would suggest

Input:  sources/india_surnames/instate_unique_ln_state_prop_v2.parquet  (git-ignored)
        work/india_clean.json (first-name counts, built by india_names.py)
Output: ../data/surnames.json and ../data/surnames.js (window.NAMEDATA.surnames)
        [[Surname, count, "regions", "top states"], …] most used first
"""
import json, os, re, hashlib
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sources", "india_surnames", "instate_unique_ln_state_prop_v2.parquet")
SHA = "9effc36c458ffd95698005718f27ce14690504e57f16bdc7199ab9a9e20e363b"
FIRST = os.path.join(ROOT, "work", "india_clean.json")
DATA = os.path.join(os.path.dirname(ROOT), "data")
KEEP = 9000          # surnames kept, most used first
MIN_TOTAL = 1500     # found at least this many times in the rolls

REGION = {"Jammu and Kashmir and Ladakh": "N", "Himachal Pradesh": "N", "Punjab": "N", "Chandigarh": "N",
          "Haryana": "N", "Delhi": "N", "Uttarakhand": "N", "Uttar Pradesh": "N", "Rajasthan": "N",
          "Madhya Pradesh": "C", "Bihar": "E", "Jharkhand": "E", "Odisha": "E", "West Bengal": "E",
          "Assam": "X", "Arunachal Pradesh": "X", "Manipur": "X", "Meghalaya": "X", "Mizoram": "X", "Nagaland": "X",
          "Sikkim": "X", "Tripura": "X", "Gujarat": "W", "Maharashtra": "W", "Goa": "W",
          "Dadra and Nagar Haveli": "W", "Daman and Diu": "W", "Andhra Pradesh": "S", "Telangana": "S",
          "Karnataka": "S", "Kerala": "S", "Tamil Nadu": "S", "Puducherry": "S", "Lakshadweep": "S",
          "Andaman and Nicobar Islands": "I"}
# rolls typed in English (Gaikwad, Thakur, Reddy): the others were romanised by machine (Gayakawad, Thaakoor)
NATURAL = {"Delhi", "Chandigarh", "Goa", "Kerala", "Andhra Pradesh", "Telangana", "Puducherry",
           "Jammu and Kashmir and Ladakh", "Andaman and Nicobar Islands", "Daman and Diu", "Dadra and Nagar Haveli",
           "Meghalaya", "Mizoram", "Nagaland", "Manipur", "Arunachal Pradesh", "Sikkim"}
SHORT = {"Jammu and Kashmir and Ladakh": "Jammu & Kashmir", "Andaman and Nicobar Islands": "Andaman & Nicobar",
         "Dadra and Nagar Haveli": "Dadra & Nagar Haveli", "Daman and Diu": "Daman & Diu"}
NOT_SURNAME = set("""devi kumari bibi begam begum khatun khatoon bai rani ben bahen bano banu bee bi khanam khanum
bewa late alias urf mr mrs smt shri sri srimati shrimati md mohd mohmad mohammad mohammed muhammad sk sheik
kumer kuamr kumr superior road nisa nissa nesa jaan jan bewah wife wo do so""".split())
SOUTH_SURNAMES = set("""pillai pillay iyer iyengar ayyar aiyar chettiar chetty gounder nadar thevar mudaliar naicker naidu
reddy rao achari asari konar vanniyar padayachi moopanar udayar servai nair menon kurup nambiar panicker warrier
pandian""".split())
RUDE = re.compile(r"fuck|shit|cunt|dick|bitch|rand(i|ee)$|chut|lund|gand(u|oo)$")


def skey(s):
    s = s.replace("aa", "a").replace("ee", "i").replace("ii", "i").replace("oo", "u").replace("uu", "u")
    return s.replace("w", "v").replace("ph", "f")


def sayable(s):
    return (not re.match(r"eu|ea[^aeiou]", s) and re.fullmatch(r"[a-z]{2,16}", s) and re.search(r"[aeiouy]", s) and not re.search(r"(.)\1\1", s)
            and not re.search(r"[^aeiouy]{4}", s) and not RUDE.search(s))


def main():
    import pyarrow.parquet as pq
    if hashlib.sha256(open(SRC, "rb").read()).hexdigest() != SHA:
        raise SystemExit("the surname table is not the published file (SHA-256 differs)")
    t = pq.read_table(SRC)
    states = [c for c in t.column_names if c not in ("last_name", "total_n")]
    d = t.to_pydict()
    first = {}
    for x in json.load(open(FIRST, encoding="utf-8")):
        for sp in x[1]:
            first[sp.lower()] = max(first.get(sp.lower(), 0), x[2] + x[3])

    groups = defaultdict(list)
    for i, s in enumerate(d["last_name"]):
        n = d["total_n"][i]
        if n < 30 or not s or not sayable(s) or s in NOT_SURNAME:
            continue
        sh = {st: d[st][i] or 0 for st in states}
        nat = n * sum(v for st, v in sh.items() if st in NATURAL)
        groups[skey(s)].append((s, n, nat, sh))

    reg_tot, grand = defaultdict(float), 0.0
    out, dropped = [], defaultdict(int)
    rows = []
    for k, sps in groups.items():
        tot = sum(n for _, n, _, _ in sps)
        if tot < MIN_TOTAL:
            continue
        best = max(sps, key=lambda r: (r[2], r[1]))
        disp, nat = best[0], sum(r[2] for r in sps)
        # typed in English by enough people; a short one by many more (not Dra, Ama, Dew)
        if best[2] < max(20 if len(disp) > 4 else 300, 0.002 * tot):
            dropped["never typed in English"] += 1
            continue
        if first.get(disp, 0) >= 0.15 * tot:
            dropped["a first name"] += 1
            continue
        sc = defaultdict(float)
        for _, n, _, sh in sps:
            for st, v in sh.items():
                sc[st] += n * v
        rows.append([disp, tot, sc, nat])
        for st, c in sc.items():
            reg_tot[REGION.get(st, "?")] += c
            grand += c
    # fold machine forms into the commoner surname next to them: Sing → Singh, Mandala → Mandal, and the same
    # consonants with the same number of vowel sounds but far less often typed in English (Prosad → Prasad,
    # Choohan → Chauhan, Shokla → Shukla)
    byname = {r[0]: r for r in rows}
    # consonants in order (an h after a consonant is breath: Kashyap / Kasyap), the first letter and the vowel sounds
    skel = lambda w: (w[0], re.sub(r"(.)\1", r"\1", re.sub(r"[aeiouyw]", "", re.sub(r"(?<=[^aeiou])h", "", w))),
                      len(re.findall(r"[aeiouy]+", w)))
    bysk = defaultdict(list)
    for r in rows:
        bysk[skel(r[0])].append(r)
    folded = set()
    for r in sorted(rows, key=lambda r: r[1]):
        disp, tot, sc, nat = r
        cands = [(byname.get(disp + "h"), 10), (byname.get(disp[:-1]) if disp.endswith("a") else None, 1.5)]
        cands += [(o, 0.5) for o in bysk[skel(disp)] if o is not r and o[3] / o[1] >= 3 * nat / tot + 0.002
                  and abs(len(o[0]) - len(disp)) <= 2]
        for o, need in cands:
            if o and o[0] not in folded and o[1] >= need * tot:
                for st, c in sc.items():
                    o[2][st] += c
                o[1] += tot
                o[3] += nat
                folded.add(disp)
                dropped["folded into a commoner spelling"] += 1
                break
    rows = sorted((r for r in rows if r[0] not in folded), key=lambda r: -r[1])
    # a father's given name in the surname place: in Tamil Nadu nearly always (Ramakrishnan, Gunasekaran), and in
    # the South a personal name from the name directory (Sriram); community surnames of the South stay
    given, given_f = set(), set()
    for r in json.load(open(os.path.join(DATA, "directory.json"), encoding="utf-8")):
        if "P" in r[5]:
            given.update(x.lower() for x in r[1].split("|"))
            if r[2] == "F":
                given_f.update(x.lower() for x in r[1].split("|"))
    keep = []
    for disp, tot, sc, nat in rows:
        s_all = sum(sc.values()) or 1
        south = sum(c for st, c in sc.items() if REGION.get(st) == "S") / s_all
        tn = sc.get("Tamil Nadu", 0) / s_all
        if disp in given_f or re.search(r"kumari$", disp):   # a woman's given name (Sultana) is not a surname
            dropped["a woman's given name"] += 1
            continue
        if disp not in SOUTH_SURNAMES and ((disp in given and south >= 0.5) or tn >= 0.5
                                           or (south >= 0.5 and re.search(r"(kumar|raj|samy|swamy|sami|swami)$", disp))):
            dropped["a given name (South)"] += 1
            continue
        keep.append((disp, tot, sc))
    rows = keep
    for disp, tot, sc in rows[:KEEP]:
        rc = defaultdict(float)
        for st, c in sc.items():
            rc[REGION.get(st, "?")] += c
        s = sum(rc.values()) or 1
        over = sorted(((c / s) / (reg_tot[rg] / grand), rg) for rg, c in rc.items() if rg != "?" and reg_tot[rg])
        regs = "".join(rg for v, rg in sorted(over, reverse=True) if v >= 1.5)
        top = [SHORT.get(st, st) for st, c in sorted(sc.items(), key=lambda kv: -kv[1])[:3] if c * 10 >= s]
        out.append([disp.capitalize(), int(tot), regs, "|".join(top)])
    print(len(groups), "sound groups;", len(rows), "kept before the cut;", len(out), "written;", dict(dropped))
    js = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(DATA, "surnames.json"), "w", encoding="utf-8").write(js)
    open(os.path.join(DATA, "surnames.js"), "w", encoding="utf-8").write(
        'window.NAMEDATA=window.NAMEDATA||{};window.NAMEDATA["surnames"]=' + js + ";\n")


if __name__ == "__main__":
    main()
