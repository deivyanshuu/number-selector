"""Build the data files of the Name finder in Naam Ank Studio (the page fetches them by relative path).

  data/tags.json         line 1: {"groups": {...}}; then one tag per line:
                         [id, label, group, parent index or -1, names using it, story tag indexes, faith]
  data/names-indic.json  one Indic name per line (list names, dictionary person names, modern names):
                         [IAST, gender, evidence, lists, in a sahasranama 0/1, tags, direct figures, linked figures,
                          meaning, who (the persons of that name), where found, spellings used abroad, babies abroad]
  data/names-exp.json    one new form per line (a compound member swapped for a synonym):
                         [IAST, gender, evidence B/C/D, source index in names-indic, rule, tags, direct, linked]
  data/names-world.json  one Muslim / Christian / Jewish / Parsi / Sikh / Western name per line:
                         [name, spellings, gender, tags, direct, linked, meaning, babies abroad]

Tags, direct and linked figures are tag indexes in base 36, joined with '.'. English spellings of Indic
names are made in the page by js/spell.js (a port of spell.py), so they are not stored.

Run: python -I "Divine Names/scripts/build_app_data.py"   (after tagger.py)
"""
import json, os, re, sys, collections, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spell
from mwfull import slp_iast

ROOT = os.path.join(HERE, "..")
OUT = os.path.join(HERE, "..", "..", "data")
STATUS = {"Verified (3+ sources)": "L3", "Confirmed (2 sources)": "L2", "Single source": "L1"}
IND = {"sanskrit", "hindi", "punjabi", "tamil", "telugu", "kannada", "malayalam", "bengali", "marathi", "gujarati",
       "odia", "nepali", "assamese", "pali"}


def NFC(s): return unicodedata.normalize("NFC", s)


def clip(s, n):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1].rstrip(" ,;") + "…"


def b36(n):
    d = "0123456789abcdefghijklmnopqrstuvwxyz"
    s = ""
    while True:
        s = d[n % 36] + s
        n //= 36
        if not n: return s


def clean_iast(f):
    f = NFC(f).lower()
    # Vedic accent marks on vowels (gó-pālá); the acute of ś (s + U+0301 when decomposed) stays
    d, out = unicodedata.normalize("NFD", f), []
    for i, c in enumerate(d):
        if c in "́̀":
            j = i - 1
            while j >= 0 and unicodedata.combining(d[j]): j -= 1
            if j >= 0 and d[j] in "aeiou": continue
        out.append(c)
    f = NFC("".join(out)).replace("-", "")
    return f


def clean_who(s):
    """Monier-Williams notes about persons, without the etymology and empty references."""
    s = re.sub(r"\((?:fr\.|cf\.|prob\.|=)[^()]*\)", "", s or "")
    s = re.sub(r"\[\s*\]|\(\s*\)", "", s)
    s = re.sub(r"\s+([,;.])", r"\1", s)
    return re.sub(r"^[\s,;.]+|[\s,;]+$", "", s)


def write_lines(path, first, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("[\n")
        items = ([first] if first is not None else []) + rows
        for i, r in enumerate(items):
            fh.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + (",\n" if i < len(items) - 1 else "\n"))
        fh.write("]\n")
    return os.path.getsize(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    I = json.load(open(os.path.join(ROOT, "work", "inventory.json"), encoding="utf-8"))
    T = json.load(open(os.path.join(ROOT, "work", "tagged.json"), encoding="utf-8"))
    TG = json.load(open(os.path.join(ROOT, "work", "tags.json"), encoding="utf-8"))
    EX = json.load(open(os.path.join(ROOT, "work", "expansions.json"), encoding="utf-8"))["forms"]

    # ---- tags (only the ones some name uses)
    used = {t[0] for t in TG["tags"] if t[4] > 0}
    # keep the parents of used tags
    par = {t[0]: t[3] for t in TG["tags"]}
    for k in list(used):
        p = par.get(k)
        while p and p not in used:
            used.add(p); p = par.get(p)
    tags = [t for t in TG["tags"] if t[0] in used]
    idx = {t[0]: i for i, t in enumerate(tags)}
    figs = TG["figures"]
    trows = []
    for tid, lab, grp, p, n in tags:
        f = figs.get(tid)
        st = [idx[s] for s in (f or {}).get("story", []) if s in idx]
        trows.append([tid, lab, grp, idx.get(p, -1), n, st, (f or {}).get("faith", "")])
    enc = lambda ks: ".".join(b36(idx[k]) for k in ks if k in idx)

    # ---- Indic names
    rows_i, keep_i, std = [], {}, collections.defaultdict(set)
    for i, (x, o) in enumerate(zip(I["indic"], T["indic"])):
        f = clean_iast(x["f"])
        if not re.fullmatch(r"[a-zāīūṛṝḷēōṃḥṅñṭḍṇśṣḻ]+", f) or len(f) < 2: continue
        src = x["src"]
        if "L" in src: ev, nl, found = STATUS.get(src["L"]["status"], "L1"), src["L"]["lists"], src["L"]["found"]
        elif "MW" in src: ev, nl, found = "MW", 0, ""
        else: ev, nl, found = "W", 0, src.get("W", "")
        sah = 1 if "Sahasranāma" in found else 0
        u = x["usage"]
        keep_i[i] = len(rows_i)
        rows_i.append([f, x["g"], ev, nl, sah, enc(o["t"]), enc(o["fd"]), enc(o["fa"]), clip(o["m"], 130),
                       clip(clean_who(o.get("who", "")), 110), clip(found, 100), "|".join(u["used"]), u["M"] + u["F"]])
        for s in [spell.standard(f)] + u["used"]:
            std[x["g"]].add(s.upper())

    # ---- new forms
    rows_e = []
    for (src, slp, g, ev, rule), o in zip(EX, T["exp"]):
        if src not in keep_i: continue
        f = clean_iast(slp_iast(slp))
        if not re.fullmatch(r"[a-zāīūṛṝḷēōṃḥṅñṭḍṇśṣḻ]+", f): continue
        rows_e.append([f, g, ev, keep_i[src], rule, enc(o["t"]), enc(o["fd"]), enc(o["fa"])])

    # ---- world names: drop the ones that repeat an Indic name, and empty repeats of another world name
    W, TW = I["world"], T["world"]
    info = collections.defaultdict(list)
    for e, o in zip(W, TW):
        for s in [e["name"]] + e["sp"]: info[s.upper()].append((e, o))
    rows_w, drop_ind, drop_rep = [], 0, 0
    for e, o in zip(W, TW):
        n = e["name"].upper()
        gs = {"M", "F"} if e["g"] == "U" else {e["g"]}
        indic_like = (o.get("o") in IND or o.get("o") is None) and set(o.get("c") or []) <= {"hindu", "sikh"}
        if indic_like and any(n in std[g] for g in gs):
            drop_ind += 1; continue
        if not o.get("m") and not o["fd"] and any(e2 is not e and (o2.get("m") or o2["fd"]) and (e2["g"] == e["g"] or e["g"] == "U")
                                                  for e2, o2 in info[n]):
            drop_rep += 1; continue
        u = e["usage"]
        sp = [e["name"]] + [s for s in e["sp"] if s.upper() != n]
        sp = [s for s in dict.fromkeys(sp) if re.fullmatch(r"[A-Za-z][A-Za-z' -]*", s)]
        if not sp: continue
        rows_w.append(["|".join(sp), e["g"], enc(o["t"]), enc(o["fd"]), enc(o["fa"]), clip(o.get("m"), 130), u["M"] + u["F"]])

    groups = dict(TG["groups"])
    sz = [write_lines(os.path.join(OUT, "tags.json"), {"groups": groups}, trows),
          write_lines(os.path.join(OUT, "names-indic.json"), None, rows_i),
          write_lines(os.path.join(OUT, "names-exp.json"), None, rows_e),
          write_lines(os.path.join(OUT, "names-world.json"), None, rows_w)]
    # script copies of the data, for the page opened straight from disk (file://), where browsers block fetch();
    # a <script src> still loads there. Not published: the artifact uses the JSON files.
    for name in ("tags", "names-indic", "names-exp", "names-world"):
        data = open(os.path.join(OUT, name + ".json"), encoding="utf-8").read()
        with open(os.path.join(OUT, name + ".js"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("window.NAMEDATA=window.NAMEDATA||{};window.NAMEDATA[" + json.dumps(name) + "]=" + data.strip() + ";\n")

    # the tags also go inside the studio page, so tag search never waits on a download
    html_p = os.path.join(OUT, "..", "naam-ank-studio.html")
    html = open(html_p, encoding="utf-8").read()
    a, b = html.index("<!--TAGS-START-->") + len("<!--TAGS-START-->"), html.index("<!--TAGS-END-->")
    blob = json.dumps([{"groups": groups}] + trows, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    open(html_p, "w", encoding="utf-8", newline="\n").write(html[:a] + blob + html[b:])
    print("tags", len(trows), "; indic", len(rows_i), "; new forms", len(rows_e), "; world", len(rows_w),
          "(dropped", drop_ind, "repeats of Indic names,", drop_rep, "empty repeats)")
    print("sizes KB:", [s // 1024 for s in sz], "total", sum(sz) // 1024)
    n_sp = sum(len(spell.spellings(r[0])) for r in rows_i) + sum(len(spell.spellings(r[0])) for r in rows_e)
    n_sp += sum(len(r[0].split("|")) for r in rows_w)
    print("English spellings in all:", n_sp)
    # test set for the JavaScript port: every 37th name
    test = {r[0]: sorted(f"{k}/{v}" for k, v in spell.spellings(r[0]).items()) for r in (rows_i + rows_e)[::37]}
    json.dump(test, open(os.path.join(ROOT, "work", "spell_test.json"), "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
