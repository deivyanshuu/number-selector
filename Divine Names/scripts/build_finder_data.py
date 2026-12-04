"""Build the name list for the Name finder tab of Naam Ank Studio.

Reads divine_names_master.csv and writes the single-word names (every spelling
the master list gives) into naam-ank-studio.html, between the
<!--NAMES-START--> and <!--NAMES-END--> markers.

Run:  python -I "Divine Names/scripts/build_finder_data.py"  (from the Numerology folder)
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
SRC = ROOT / "Divine Names" / "divine_names_master.csv"
HTML = ROOT / "naam-ank-studio.html"

STATUS = {"Verified (3+ sources)": 3, "Confirmed (2 sources)": 2, "Single source": 1}


def clip(s, n):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def main():
    rows = list(csv.DictReader(SRC.open(encoding="utf-8-sig")))
    out = []
    for r in rows:
        if r["Single-word name"] != "yes":
            continue
        spell = []
        for s in [r["English"], r["Short form"]] + [x for x in r["Other spellings"].split(",")]:
            s = s.strip()
            if s and re.fullmatch(r"[A-Za-z]+", s) and s.upper() not in {x.upper() for x in spell}:
                spell.append(s[0].upper() + s[1:].lower())
        if not spell:
            continue
        found = [f.strip() for f in r["Found in (list #number)"].split(";") if f.strip()]
        sah = [f for f in found if "Sahasranām" in f]
        out.append([
            "|".join(spell),
            r["Gender"],
            STATUS.get(r["Status"], 1),
            int(r["No. of lists"] or 0),
            len(sah),
            clip(r["Deities"], 60),
            clip("; ".join(sah + [f for f in found if f not in sah]), 150),
            clip(r["Meaning (Monier-Williams / Apte)"], 90),
            r["IAST"],
        ])
    data = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = HTML.read_text(encoding="utf-8")
    start, end = "<!--NAMES-START-->", "<!--NAMES-END-->"
    i, j = html.index(start) + len(start), html.index(end)
    HTML.write_text(html[:i] + data + html[j:], encoding="utf-8", newline="\n")
    print(f"{len(out)} names, {sum(len(x[0].split('|')) for x in out)} spellings, {len(data) // 1024} KB")


if __name__ == "__main__":
    main()
