"""CSV copies of the Name finder data, for reading in a spreadsheet (run after build_app_data.py).

  tags.csv           every tag: id, label, group, parent, number of names, story tags (for figures)
  names_tagged.csv   every name with its meaning, figures, story tags and tags
  all_spellings.csv  every English spelling with its rule codes (over a million rows: too many for one Excel
                     sheet, so it is CSV only; open it in a text editor, a database or Python)
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spell

D = os.path.join(HERE, "..", "..", "data")
OUT = os.path.join(HERE, "..")
EV = {"L3": "Sacred lists, verified (3+ sources)", "L2": "Sacred lists, confirmed (2 sources)", "L1": "Sacred lists, single source",
      "MW": "Person named in Monier-Williams", "W": "Modern Indian name", "B": "New form, dictionary word",
      "C": "New form, found in texts", "D": "New form, not found in any source", "X": "World name"}


def load(n): return json.load(open(os.path.join(D, n), encoding="utf-8"))


def main():
    T = load("tags.json"); groups, tags = T[0]["groups"], T[1:]
    idx = lambda s: [int(x, 36) for x in s.split(".")] if s else []
    lab = lambda ids: "; ".join(tags[i][1] for i in ids)
    with open(os.path.join(OUT, "tags.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh); w.writerow(["Tag id", "Label", "Group", "Parent", "Names", "Story (figures)"])
        for t in tags:
            w.writerow([t[0], t[1], groups.get(t[2], t[2]), tags[t[3]][1] if t[3] >= 0 else "", t[4], lab(t[5])])
    I, E, W = load("names-indic.json"), load("names-exp.json"), load("names-world.json")
    split = lambda ids: ("; ".join(tags[i][1] for i in ids if tags[i][2] not in ("story",)))
    story = lambda fd: "; ".join(dict.fromkeys(tags[s][1] for f in fd for s in tags[f][5]))
    def grp(ids, gs): return "; ".join(tags[i][1] for i in ids if tags[i][2] in gs)
    def rest(ids): return "; ".join(tags[i][1] for i in ids if tags[i][2] not in ("faith", "origin", "astro", "usage"))
    n_sp = 0
    with open(os.path.join(OUT, "names_tagged.csv"), "w", encoding="utf-8-sig", newline="") as fh, \
         open(os.path.join(OUT, "all_spellings.csv"), "w", encoding="utf-8", newline="") as fs:
        w = csv.writer(fh); s = csv.writer(fs)
        w.writerow(["Kind", "Name", "Standard spelling", "Gender", "Evidence", "Meaning", "Name of (figure)", "Linked figures",
                    "Story tags", "Community", "Origin", "Usage", "Name letter", "Tags", "In the texts", "Where found", "New form of / rule"])
        s.writerow(["Spelling", "Rule codes", "Name (IAST)", "Gender", "Evidence", "Kind"])
        for r in I:
            t, fd, fa = idx(r[5]), idx(r[6]), idx(r[7])
            w.writerow(["Indic", r[0], spell.standard(r[0]), r[1], EV[r[2]], r[8], lab(fd), lab(fa), story(fd), grp(t, ["faith"]),
                        grp(t, ["origin"]), grp(t, ["usage"]), grp(t, ["astro"]), rest(t), r[9], r[10], ""])
            for sp, c in spell.spellings(r[0]).items():
                s.writerow([sp, c, r[0], r[1], r[2], "Indic"]); n_sp += 1
        for r in E:
            t, fd, fa = idx(r[5]), idx(r[6]), idx(r[7])
            w.writerow(["New form", r[0], spell.standard(r[0]), r[1], EV[r[2]], I[r[3]][8], lab(fd), lab(fa), story(fd), grp(t, ["faith"]),
                        grp(t, ["origin"]), grp(t, ["usage"]), grp(t, ["astro"]), rest(t), "", "", I[r[3]][0] + " (" + r[4] + ")"])
            for sp, c in spell.spellings(r[0]).items():
                s.writerow([sp, c, r[0], r[1], r[2], "New form"]); n_sp += 1
        for r in W:
            t, fd, fa = idx(r[2]), idx(r[3]), idx(r[4])
            sps = r[0].split("|")
            w.writerow(["World", sps[0], sps[0], r[1], EV["X"], r[5], lab(fd), lab(fa), story(fd), grp(t, ["faith"]),
                        grp(t, ["origin"]), grp(t, ["usage"]), grp(t, ["astro"]), rest(t), "", "", ""])
            for k, sp in enumerate(sps):
                s.writerow([sp, "" if not k else "V", sps[0], r[1], "X", "World"]); n_sp += 1
    print("tags", len(tags), "; names", len(I) + len(E) + len(W), "; spellings", n_sp)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
