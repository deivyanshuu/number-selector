"""Build the Pairing Combination Theory data from the slide transcriptions.

Input : data/pairing-slides/*.json  (one file per class or sweep; one object per slide,
        transcribed word for word from the class screenshots)
Output: data/pairing-combinations.json   (all combinations, keyed "1-2-3")
        pairing-combinations.md          (readable notes, same text)
        notes-kb.md                      (section between the PAIR-SLIDES markers)
        naam-ank-studio.html             (embedded copy in <script id="pairSlides"> and the notes library)

Run from the repo root:  python3 -I tools/build_pairing_combinations.py
"""
import glob, itertools, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

# Where the slide itself speaks of the combination as a whole (not one area of life).
# Only these get an "overall" tone; every other slide only has its own words.
OVERALL = {
    "1-2-3": "good", "1-2-3-4": "good", "1-2-4-5": "good", "4-6-7": "good", "1-2-3-5-8": "good",
    "1-3-4-5-6": "good", "1-4-5-6-8": "good",
    "2-4-8": "bad", "1-4-7-8": "bad", "1-5-7-8": "bad",
    "1-2-6-8": "mixed", "1-2-3-7": "mixed",
    "3-4-5-6": "good", "1-2-3-4-7-8": "bad",
    "1-2-3-5-7-8": "bad", "1-3-4-6-7-8": "bad", "2-3-5-6-7-8": "bad", "2-4-5-6-7-8": "bad",
}

def class_no(c):
    m = re.match(r"(\d+)-", c); return int(m.group(1)) if m else None

slides = []
for f in sorted(glob.glob("data/pairing-slides/*.json")):
    slides += json.load(open(f, encoding="utf-8"))

TONES = json.load(open("data/pairing-tones.json", encoding="utf-8"))  # per box: +2 strongly positive .. -2 strongly negative

def course_score(t):
    if not t: return None
    v = round(sum(t) / len(t) * 2) / 2  # average of the boxes, to the nearest half
    return max(-2.0, min(2.0, v))

combos = {}
for s in slides:
    k = s["combo"]
    if k not in TONES or len(TONES[k]) != len(s["points"]):
        sys.exit("data/pairing-tones.json needs one tone per box for " + k)
    if k in combos:
        sys.exit("Duplicate slide for " + k + ": " + combos[k]["file"] + " and " + s["file"])
    combos[k] = {
        "class": class_no(s["class"]),
        "file": s["class"] + "/" + s["file"],
        "points": s["points"],
        "course_says": s.get("verdict"),
        "rules": s.get("rules") or [],
        "overall": OVERALL.get(k),
        "tones": TONES.get(k),
        "score": course_score(TONES.get(k)),
        "unreadable": s.get("unreadable") or [],
    }

every = ["-".join(map(str, c)) for n in range(2, 9) for c in itertools.combinations(range(1, 9), n)]
order = {k: i for i, k in enumerate(every)}
keys = sorted(combos, key=lambda k: order.get(k, 1e9))
missing = [k for k in every if k not in combos]

out = {
    "source": "JyotirVastu Academy numerology course, Pairing Combination Theory classes 25 onward (slide screenshots). Text copied word for word from each slide.",
    "note": "points = the slide's boxes. course_says = a box where the slide itself says the combination is good or not (often for one area of life only). overall = set only where the slide speaks of the combination as a whole. unreadable = words hidden by the watermark. The owner's own ratings in the app always come first.",
    "format": {
        "combos": "keyed by the numbers joined with '-', smallest first (e.g. '1-2-3'); numbers are 1 to 8",
        "class": "course class number (25 = Pairing Combination Theory 1)",
        "file": "screenshot the text was read from, under course-slides/<week>/",
        "points": "the slide's boxes, word for word",
        "course_says": "a box where the slide itself calls the combination good or not (often one area of life only), else null",
        "rules": "condition or advice boxes (e.g. 'If the name number is 2...'), else []",
        "overall": "'good' / 'bad' / 'mixed' only where the slide judges the combination as a whole, else null",
        "tones": "one number per box: +2 strongly positive, +1 positive, 0 neutral or mixed, -1 negative, -2 strongly negative (Claude's reading of each box)",
        "score": "average of tones to the nearest 0.5, from -2 to +2 (course score); the owner's own rating in the app always comes first",
        "unreadable": "words partly hidden by the watermark, read from the visible letters",
    },
    "count": len(keys), "missing": missing,
    "combos": {k: combos[k] for k in keys},
}
json.dump(out, open("data/pairing-combinations.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# readable notes (same text)
def md_lines(heading):
    L = [heading, "", "Word for word from the course slides (JyotirVastu Academy, Pairing Combination Theory). " +
         "Combinations are the numbers (1 to 8) that come the same number of times in the full name. " +
         "Course score: average of the boxes, each read as +2 strongly positive to -2 strongly negative.", ""]
    for n in range(2, 9):
        ks = [k for k in keys if len(k.split("-")) == n]
        if not ks: continue
        L += ["### " + str(n) + "-number combinations", ""]
        for k in ks:
            c = combos[k]
            L.append("#### " + k + " (class " + str(c["class"]) + ", course score " + ("%+g" % c["score"]) + ")")
            for p in c["points"]: L.append("- " + p)
            if c["overall"]: L.append("- Overall on the slide: " + c["overall"])
            for u in c["unreadable"]: L.append("- (Watermark: " + u + ")")
            L.append("")
    L.append("Not captured yet: " + (", ".join(missing) if missing else "none"))
    return L

open("pairing-combinations.md", "w", encoding="utf-8").write("\n".join(md_lines("# Pairing combinations (course slides)")) + "\n")

# notes library section
kb = open("notes-kb.md", encoding="utf-8").read()
sec = "<!--PAIR-SLIDES-START-->\n" + "\n".join(md_lines("## PAIRING COMBINATIONS: COURSE SLIDES [classes 25 onward]")) + "\n<!--PAIR-SLIDES-END-->\n"
if "<!--PAIR-SLIDES-START-->" in kb:
    kb = re.sub(r"<!--PAIR-SLIDES-START-->.*?<!--PAIR-SLIDES-END-->\n", lambda m: sec, kb, flags=re.S)
else:
    endm = "=== END OF NOTES"
    assert kb.count(endm) == 1
    i = kb.index(endm)
    kb = kb[:i] + sec + "\n" + kb[i:]
open("notes-kb.md", "w", encoding="utf-8").write(kb)

# embed in the app
html = open("naam-ank-studio.html", encoding="utf-8").read()
emb = {k: [combos[k]["points"], combos[k]["course_says"], combos[k]["overall"], combos[k]["class"], combos[k]["score"]] for k in keys}
js = json.dumps(emb, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
assert html.count("<!--PAIRS-START-->") == 1 and html.count("<!--PAIRS-END-->") == 1
html = re.sub(r"<!--PAIRS-START-->.*?<!--PAIRS-END-->", lambda m: "<!--PAIRS-START-->" + js + "<!--PAIRS-END-->", html, flags=re.S)
assert html.count("<!--KB-START-->") == 1
html = re.sub(r"(<!--KB-START-->\n).*?(<!--KB-END-->)", lambda m: m.group(1) + kb + m.group(2), html, flags=re.S)
assert "</script" not in kb.lower()
open("naam-ank-studio.html", "w", encoding="utf-8").write(html)
print("combinations:", len(keys), "missing:", len(missing))
