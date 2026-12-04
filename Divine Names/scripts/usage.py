"""Baby-name counts from official registers abroad:
  ONS   England and Wales, every name given to 3+ babies a year, 1996-2025 (Office for National Statistics)
  ONT   Ontario, Canada, names given 5+ times a year, 1913-2022 (Government of Ontario open data)
Output work/usage.json: {lowercase spelling: {"M": count, "F": count, "first": year, "last": year,
                                                "recent": count since 2005}}
"""
import csv, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "sources", "modern")
OUT = os.path.join(HERE, "..", "work", "usage.json")

U = {}


def add(name, g, year, n):
    name = re.sub(r"\s+", " ", str(name)).strip()
    if not name or not isinstance(n, (int, float)) or n <= 0: return
    k = name.lower()
    u = U.setdefault(k, {"M": 0, "F": 0, "first": year, "last": year, "recent": 0, "ons": 0, "ont": 0})
    u[g] += int(n)
    u["first"] = min(u["first"], year); u["last"] = max(u["last"], year)
    if year >= 2005: u["recent"] += int(n)


def ons():
    import xlrd, openpyxl
    for fn in sorted(glob.glob(os.path.join(SRC, "ons", "*"))):
        g = "M" if os.path.basename(fn).startswith("boys") else "F"
        if "1996to2016" in fn:
            b = xlrd.open_workbook(fn)
            s = b.sheet_by_name("Boys" if g == "M" else "Girls")
            years = {}
            for c in range(s.ncols):
                v = s.cell_value(4, c)
                if isinstance(v, float): years[c + 1] = int(v)      # count column is right of the year's rank
            for r in range(6, s.nrows):
                nm = s.cell_value(r, 0)
                for c, y in years.items():
                    v = s.cell_value(r, c)
                    if isinstance(v, float): add(nm, g, y, v); U[nm.strip().lower()]["ons"] += int(v)
            continue
        y = int(re.search(r"(20\d\d)", os.path.basename(fn)).group(1))
        if fn.endswith(".xls"):
            b = xlrd.open_workbook(fn)
            s = b.sheet_by_name("Table 6")
            rows = [[s.cell_value(r, c) for c in range(s.ncols)] for r in range(s.nrows)]
        else:
            w = openpyxl.load_workbook(fn, read_only=True)
            sn = [n for n in w.sheetnames if n.replace(" ", "_") in ("Table_6", "6")][0]
            rows = [list(r) for r in w[sn].iter_rows(values_only=True)]
        hdr = None
        for r in rows:
            cells = [str(x).strip() if x is not None else "" for x in r]
            if hdr is None:
                if "Name" in cells and any(c.startswith("Count") for c in cells):
                    hdr = (cells.index("Name"), [i for i, c in enumerate(cells) if c.startswith("Count")][0])
                continue
            nm, ct = r[hdr[0]], r[hdr[1]]
            if isinstance(nm, str) and isinstance(ct, (int, float)):
                add(nm, g, y, ct); U[nm.strip().lower()]["ons"] += int(ct)


def ontario():
    for g, fn in (("F", "ontario_female.csv"), ("M", "ontario_male.csv")):
        for r in csv.reader(open(os.path.join(SRC, fn), encoding="utf-8-sig", errors="replace")):
            try:
                y, nm, n = int(r[0]), r[1], int(r[2])
            except (ValueError, IndexError):
                continue
            add(nm, g, y, n); U[nm.strip().lower()]["ont"] += n


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ons(); ontario()
    json.dump(U, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print(len(U), "spellings;", sum(1 for u in U.values() if u["ons"]), "in ONS;", sum(1 for u in U.values() if u["ont"]), "in Ontario")
    for k in ["aarav", "arjun", "priya", "gurpreet", "harpreet", "muhammad", "fatima", "aisha", "simran", "ananya", "krish", "shreya", "joseph", "ezra"]:
        print(k, U.get(k))
