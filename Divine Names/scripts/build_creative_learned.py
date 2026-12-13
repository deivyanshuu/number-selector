#!/usr/bin/env python3
"""Turn the big creative-name corpus (data/creative-corpus.tsv.gz, built by build_creative_corpus.py)
into the small file the app reads: data/creative-learned.json (+ .js for opening the page from disk).

For each kind of account (YouTube creator, gaming, music, art, acting/comedy, sport, writer) it keeps:
  - how real accounts are built (own name alone, name + word, name + affix, invented …) with their share
  - the words real accounts put before their name (The, Its, IAm, Real, TheReal, Mr, Dr …) with counts
  - the words they put after it (Official, TV, Music, Vlogs, Plays, Art, Writes …) with counts
    only words that mean something: a dictionary word, not a person's name or surname, not a country code
  - the same for Indian accounts when there are enough of them
For stage names and pen names it keeps the shape (two words, one word, initials + surname …) and how much
of the real name they keep. No real name, handle or person is written to the output: only counts of affixes.
"""
import csv, gzip, json, os, re, collections, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CORPUS = os.path.join(ROOT, "data", "creative-corpus.tsv.gz")
OUT = os.path.join(ROOT, "data", "creative-learned.json")
OUTJS = os.path.join(ROOT, "data", "creative-learned.js")

try:
    from wordfreq import zipf_frequency
except ImportError:  # pip install wordfreq
    zipf_frequency = None

SOCIAL = {"instagram", "youtube", "tiktok", "twitch", "youtube-list", "instagram-list", "twitch-list", "tiktok-list"}
SOUTH_ASIA = {"IN", "PK", "BD", "NP", "LK"}
WHERE = [  # id, label, corpus groups
    ("creator", "YouTube / creator", ["creator"]),
    ("gamer", "Gaming / streaming", ["gamer"]),
    ("music", "Music / singer", ["music"]),
    ("art", "Art, photo, design", ["art"]),
    ("screen", "Acting / comedy", ["screen"]),
    ("sport", "Sport / fitness", ["sport"]),
    ("writer", "Writer / poet", ["writer"]),
]
# country codes, other languages' spellings and words that only sound like a role: never offered
NOT_WORD = set("""uk us usa in fr br jp kr de es it mx ar ru cn au ca id ph th vn tr pl nl se no dk fi
oficial officiel offical musique musica musik the and with for you off one man men boy boys girl girls
kid baby like not are all ones more here now only himself herself is x xo x0 ig ttv yt tiktok insta ki ka
inc ltd co group hq global online fc fan fanpage page info staff topic real chan mann berg son ski stein
lee kim park""".split())
# a few words the corpus spells as two parts or that need a capital fixed for display
SHOW = {"tv": "TV", "yt": "YT", "hq": "HQ", "dj": "DJ", "mc": "MC", "iam": "IAm", "thereal": "TheReal", "its": "Its",
        "im": "Im", "mr": "Mr", "dr": "Dr", "ms": "Ms", "mrs": "Mrs", "lil": "Lil", "ur": "Ur"}

def show(w):
    return SHOW.get(w, w[:1].upper() + w[1:])

# the words a handle may end with: what the account does or is about. The corpus decides their order and
# share; this list only keeps out names, surnames, codes and syllables (Nico, Ch, La), so nothing random is offered
ROLE = set("""official tv music band singer sings songs song beats records recordings sound piano pianist guitar
violin drums drummer bass jazz rock rap rapper dj mc live show channel world studio studios productions films film
movies media comedy comedian actor actress drama dance dancer acting voice podcast pod talks talk news daily life
lifestyle vlogs vlog vlogger tech games gaming gamer plays play clips streams stream esports pro twitch shorts
kitchen cooks food recipes chef eats bakes travels travel trips fitness fit gym coach yoga sport sports team racing
boxing rugby judo football cricket chess golf tennis art arts artist draws drawing paints design designs designer
photo photos photography photographer films makeup beauty style fashion model books book writes writer author poet
poetry stories tales diaries words pen ink press comics anime craft crafts creations works lab labs academy
classes tutorials learns science history kids family fam crew squad club tribe daily diary journal notes""".split())

def meaningful(w, names):
    return w in ROLE

def load_names():
    names = set()
    try:
        for r in json.load(open(os.path.join(ROOT, "data", "directory.json"))):
            for s in r[1].split("|"):
                names.add(s.lower())
    except OSError:
        pass
    try:
        for r in json.load(open(os.path.join(ROOT, "data", "surnames.json"))):
            names.add(str(r[0]).lower())
    except OSError:
        pass
    # common role words that are also someone's name stay usable
    for w in ("art", "music", "books", "tech", "star", "king", "queen", "chef", "coach", "guru", "dance", "joy", "hope",
              "media", "vlogs", "plays", "studio", "kitchen", "tales", "stories", "life", "world", "family", "beats"):
        names.discard(w)
    return names

def shares(counter, n, k, min_count=3):
    return [[show(w), round(c / n, 4), c] for w, c in counter.most_common(k) if c >= min_count]

def blank():
    return {"n": 0, "styles": collections.Counter(), "pre": collections.Counter(), "suf": collections.Counter(), "ends": collections.Counter()}

def add(b, r, names):
    b["n"] += 1
    st = r["style"]
    b["styles"][st] += 1
    aff = r["affix"]
    for part in aff.split("|"):
        if part.startswith("pre:"):
            a = part[4:]
            if a not in NOT_WORD or a in ("the", "its", "im", "iam", "real", "thereal", "mr", "dr", "dj", "mc", "lil", "big"):
                b["pre"][a] += 1
        elif part.startswith("suf:"):
            a = part[4:].replace("+digits", "")
            if a != "digits" and meaningful(a, names):
                b["suf"][a] += 1
                b["ends"][a] += 1
            elif a in ("india", "hindi", "desi", "ji", "wala", "wali", "bhai"):
                b["suf"][a] += 1
        elif part.startswith("word:") and st == "name+word":
            # the other part of a name + word handle, kept only when it is one real word (SnehaCooks → cooks)
            w = part[5:]
            if meaningful(w, names):
                b["ends"][w] += 1

def pack(b):
    n = max(1, b["n"])
    styles = [[s, round(c / n, 4)] for s, c in b["styles"].most_common() if s != "?" and c / n >= 0.005]
    return {"n": b["n"], "styles": styles, "pre": shares(b["pre"], n, 14), "suf": shares(b["suf"], n, 40),
            "ends": shares(b["ends"], n, 60, 4)}

def main():
    names = load_names()
    acc = {w[0]: blank() for w in WHERE}
    ind = {w[0]: blank() for w in WHERE}
    allin = blank()
    group_to = {g: w[0] for w in WHERE for g in w[2]}
    shape = {p: {"n": 0, "styles": collections.Counter(), "keeps": collections.Counter(), "in_n": 0,
                 "in_styles": collections.Counter(), "in_keeps": collections.Counter()} for p in ("stage", "pen")}
    total = 0
    with gzip.open(CORPUS, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            total += 1
            p = r["platform"]
            if p in ("stage", "pen"):
                s = shape[p]
                s["n"] += 1; s["styles"][r["style"]] += 1; s["keeps"][r["affix"] or "?"] += 1
                if r["country"] in SOUTH_ASIA:
                    s["in_n"] += 1; s["in_styles"][r["style"]] += 1; s["in_keeps"][r["affix"] or "?"] += 1
                continue
            if p not in SOCIAL or r["style"] == "?":
                continue
            w = group_to.get(r["group"])
            if not w:
                continue
            add(acc[w], r, names)
            if r["country"] in SOUTH_ASIA:
                add(ind[w], r, names)
                add(allin, r, names)
    out = {"built": datetime.date.today().isoformat(), "total": total,
           "note": "Counts from public account names (Wikidata, public top-channel lists). Shares are of the accounts of that kind.",
           "where": [], "india_all": pack(allin), "names": {}}
    for wid, lab, _ in WHERE:
        e = {"id": wid, "lab": lab}
        e.update(pack(acc[wid]))
        if ind[wid]["n"] >= 60:
            e["india"] = pack(ind[wid])
        out["where"].append(e)
    for p, s in shape.items():
        n, m = max(1, s["n"]), max(1, s["in_n"])
        out["names"][p] = {"n": s["n"], "styles": [[k, round(c / n, 4)] for k, c in s["styles"].most_common() if c / n >= 0.003],
                           "keeps": [[k, round(c / n, 4)] for k, c in s["keeps"].most_common() if k != "?"],
                           "india": {"n": s["in_n"], "styles": [[k, round(c / m, 4)] for k, c in s["in_styles"].most_common() if c / m >= 0.003],
                                     "keeps": [[k, round(c / m, 4)] for k, c in s["in_keeps"].most_common() if k != "?"]}}
    js = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    open(OUT, "w", encoding="utf-8").write(js)
    open(OUTJS, "w", encoding="utf-8").write('window.NAMEDATA=window.NAMEDATA||{};window.NAMEDATA["creative-learned"]=' + js + ";\n")
    print("wrote", OUT, len(js), "bytes from", total, "names")
    for e in out["where"]:
        print(e["id"], e["n"], "pre", [x[0] for x in e["pre"][:8]], "\n   ends", [x[0] for x in e["ends"][:30]])
        if "india" in e:
            print("   india", e["india"]["n"], [x[0] for x in e["india"]["ends"][:15]])

if __name__ == "__main__":
    main()
