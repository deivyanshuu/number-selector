"""Print the tags of some names, for hand checking.  python tagreview.py rAma sItA ...  (SLP1 stems or English names)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.stdout.reconfigure(encoding="utf-8")
I = json.load(open(os.path.join(ROOT, "work", "inventory.json"), encoding="utf-8"))
T = json.load(open(os.path.join(ROOT, "work", "tagged.json"), encoding="utf-8"))
TG = json.load(open(os.path.join(ROOT, "work", "tags.json"), encoding="utf-8"))
lab = {t[0]: t[1] for t in TG["tags"]}
figs = TG["figures"]
show_story = "-s" in sys.argv
for q in [a for a in sys.argv[1:] if a != "-s"]:
    hits = [(x, o) for x, o in zip(I["indic"], T["indic"]) if x["s"] == q] + \
           [(e, o) for e, o in zip(I["world"], T["world"]) if e["name"].lower() == q.lower()]
    for x, o in hits[:2]:
        nm = x.get("f") or x.get("name")
        print("==", nm, x.get("g"), "|", o.get("m", x.get("m", ""))[:110])
        if o.get("who"): print("   who:", o["who"][:110])
        print("   tags:", ", ".join(lab.get(k, k).split(" (")[0] if not k.startswith(("nl", "rl", "am:")) else k + "=" + lab.get(k, k)[:30] for k in o["t"]))
        print("   direct:", [lab.get(k, k) for k in o["fd"]], " linked:", [lab.get(k, k) for k in o["fa"]][:8])
        if show_story:
            st = sorted({s for f in o["fd"] for s in figs.get(f, {}).get("story", [])})
            print("   story:", ", ".join(lab.get(s, s) for s in st))
