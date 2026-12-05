"""Build the name directory of the Name finder: one entry per name (one meaning), its spellings inside,
and the uses the name suits (category).

Inputs
  data/names-indic.json, data/names-world.json, data/tags.json   (made by build_app_data.py)
  Divine Names/work/usage.json        babies registered in England & Wales and Ontario, by spelling
  Divine Names/curated/modern_*.txt   names people give today, with meanings (hand-made)
  Divine Names/curated/avoid.txt      words that make a name unfit for a person
  Divine Names/curated/brand_genres_*.txt   profession, channel and business genres

Categories (letters in the 'cats' field)
  P  personal name: for a baby or a person
  S  stage or screen name (performers, actors, singers, writers): every P name, plus artistic
     epithets such as Mṛganayanī that are not used as personal names
  G  gamer tag or dark stage name: fierce, war and death names (Yamarāja, Kāla, Bhairava)
  D  devotional only: long epithets from the sacred lists and compounds that read as a full name
     (Kīrtivarman, Īśānādibrahmamayī). Shown only when asked for.
Names that are never right for a person (the god of desire, negative meanings) are left out.

Style: m modern (given to babies since about 2005), c classic (in use, older), t traditional
(from the texts only).

Output  data/directory.json and data/directory.js (window.NAMEDATA.directory)
        data/brands.json and data/brands.js       (window.NAMEDATA.brands)
Run:    python -I "Divine Names/scripts/build_directory.py"
"""
import glob
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spell  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "data")
CUR = os.path.join(ROOT, "Divine Names", "curated")
WORK = os.path.join(ROOT, "Divine Names", "work")

# ---------------------------------------------------------------- inputs
def read_lines_json(path):
    return json.load(open(path, encoding="utf-8"))


TAGS = read_lines_json(os.path.join(DATA, "tags.json"))[1:]
LABEL = [t[1] for t in TAGS]
GROUP = [t[2] for t in TAGS]
IDX = {l: i for i, l in enumerate(LABEL)}
USAGE = json.load(open(os.path.join(WORK, "usage.json"), encoding="utf-8"))


def tagset(s):
    return {int(x, 36) for x in s.split(".") if x}


def ids(*labels):
    return {IDX[l] for l in labels if l in IDX}


T_USED = ids("Used by families in the UK / Canada", "Popular in the UK / Canada (100+ babies)")
T_INDIA = ids("Common given name in India")
T_MODERN = ids("Popular modern Indian name")
T_NEG = ids("Unpleasant or negative meaning", "Sorrow, grief", "Disease", "Dead", "Poverty", "Blind", "Lame",
            "Thief", "Evil", "Wicked", "Pain", "Trouble", "Gloomy", "Inferior", "Unfit", "Abandoned", "Greedy",
            "Cruel", "Poison", "Darkness, gloom", "Unhappiness", "Deceit", "Fraud", "Semen", "Crying", "Broken",
            "Hindrance", "Fetter", "Uncomfortable", "Uneasy", "Wrong", "Disagreeable", "Perishing", "Sleeping")
T_FIERCE = ids("Fierce, formidable", "Wrath, anger", "Death, the end", "Destruction", "Demon, asura", "War, battle",
               "Destroyer", "Dangerous", "Destroying", "Annihilating", "Annihilation", "Fighting", "Attack",
               "Formidable", "Killing", "Violent", "Danger", "Furious", "Terrible", "Fang", "Roaring", "Thunderbolt",
               "Name of a demon (Asura, Rākṣasa, Daitya)")
T_ARTS = ids("Music, melody", "Sound, voice", "Sweet voice", "Song", "Singing", "Singer", "Tune", "Harmony", "Flute",
             "Lute", "Name of an Apsaras (celestial dancer)", "Name of a Gandharva or Vidyādhara (celestial musician)",
             "Name of a rāga or metre")
T_STAGE = ids("Name of an Apsaras (celestial dancer)", "Name of a Gandharva or Vidyādhara (celestial musician)",
              "Name of a rāga or metre")
# artistic epithets of beauty that suit a stage name (Mṛganayanī 'doe-eyed', Kamalalocanā)
BEAUTY_END = ("nayanā", "nayanī", "nayana", "locanā", "locana", "netrā", "akṣī")
T_PERSON = ids("Name of a king or prince in the texts", "Name of a queen or princess in the texts",
               "Name of a sage (Ṛṣi, Muni)", "Name of a poet or author", "Name of a person in the epics and Purāṇas",
               "Name of a god or goddess", "Sikh Guru or saint", "Prophet in the Bible or the Qur'ān",
               "Apostle or disciple of Jesus", "Jaina saint (Jina, Tīrthaṃkara)")
T_LOVE = ids("Desire, passion", "Passion", "Lover", "Passionate")
FAITH = {"Hindu": "h", "Jain": "j", "Buddhist": "b", "Sikh": "s", "Muslim": "m", "Christian": "c", "Jewish": "e",
         "Parsi / Zoroastrian": "p", "Western (European)": "w"}
T_FAITH = {IDX[k]: v for k, v in FAITH.items() if k in IDX}
GOOD_GROUPS = {"divine", "power", "wisdom", "prosperity", "love", "beauty", "joy", "light", "nature", "animals",
               "plants", "water", "earth", "virtue", "strength", "sound"}
FIG_AVOID = ids("Kāmadeva", "Rāvaṇa", "Kāmaśāstra")
# meaning groups offered as a filter: letter code -> tag group
MGROUPS = {"d": "divine", "p": "power", "w": "wisdom", "r": "prosperity", "l": "love", "b": "beauty", "j": "joy",
           "t": "light", "n": "nature", "a": "animals", "f": "plants", "o": "water", "e": "earth", "v": "virtue",
           "s": "strength", "m": "sound", "y": "family", "i": "time"}
G2C = {g: c for c, g in MGROUPS.items()}

AVOID = []  # (word, kind)
for ln in open(os.path.join(CUR, "avoid.txt"), encoding="utf-8"):
    ln = ln.strip()
    if ln and not ln.startswith("#"):
        w, k, _ = (ln.split("|") + ["", ""])[:3]
        AVOID.append((unicodedata.normalize("NFC", w.lower()), k))


def avoid_kind(iast, spellings):
    """X if the name holds a never-for-a-person word, G if a dark word, '' otherwise. A word counts
    when it is the whole name or a member at its start or end (so kalā 'art' is not kāla 'death')."""
    forms = [iast] + [s.lower() for s in spellings]
    kind = ""
    for w, k in AVOID:
        for f in forms:
            if f == w or (f.startswith(w) and len(f) - len(w) >= 3) or (f.endswith(w) and len(f) - len(w) >= 2):
                if k == "X":
                    return "X"
                kind = "G"
    return kind


# ---------------------------------------------------------------- helpers
def syllables(s):
    s = s.lower()
    s = re.sub(r"y(?=[aeiou])", "Y", s)  # y before a vowel is a consonant
    return max(1, len(re.findall(r"[aeiouy]+", s)))


def norm(s):
    """Key that joins spellings of one name: Ishaan/Ishan/Eshaan, Laxmi/Lakshmi, Zoya/Zoyaa."""
    k = s.lower()
    k = re.sub(r"[^a-z]", "", k)
    k = k.replace("x", "ksh").replace("w", "v").replace("ee", "i").replace("oo", "u").replace("ou", "au")
    k = re.sub(r"(.)\1+", r"\1", k)
    k = re.sub(r"^e(?=sh)", "i", k)  # Eshaan = Ishaan
    k = re.sub(r"(?<=[^aeious])h", "", k)  # Adithya = Aditya, Preethi = Preeti (sh kept: Shane is not Sana)
    k = re.sub(r"[ae]$", "", k)  # Keshava = Keshav, Radhika ≠ (Radhik is a different key only for boys)
    return k


def recent(sp):
    u = USAGE.get(sp.lower())
    return (u or {}).get("recent", 0)


def total(sp, g=None):
    u = USAGE.get(sp.lower())
    if not u:
        return 0
    return u.get(g, 0) if g in ("M", "F") else u.get("M", 0) + u.get("F", 0)


def clip(s, n):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1].rstrip(" ,;") + "…"


class Name:
    __slots__ = ("sp", "g", "comm", "style", "cats", "meaning", "src", "usage", "groups", "curated", "iast", "sacred",
                 "dark")

    def __init__(self, sp, g):
        self.sp, self.g = list(sp), g
        self.comm, self.style, self.cats = set(), "t", set()
        self.meaning, self.src, self.usage, self.groups = "", "", 0, set()
        self.curated, self.iast, self.sacred, self.dark = False, "", "", False


BY_KEY = {}   # fuzzy key -> curated name (Ishan, Eshaan … join the curated Ishaan)
BY_SP = {}    # (source, exact spelling, gender) -> name
ALL = []
SOURCE = ["cur"]  # which source is being read; names of different sources join only through a curated name


def find(sp, g):
    for s in sp:
        n = BY_KEY.get((norm(s), g)) or BY_SP.get((SOURCE[0], s.lower(), g))
        if n:
            return n
    return None


def register(n):
    ALL.append(n)
    for s in n.sp:
        BY_SP.setdefault((SOURCE[0], s.lower(), n.g), n)
        if n.curated:
            BY_KEY.setdefault((norm(s), n.g), n)


def merge(n, sp, **kw):
    # a curated name takes from other sources only true spellings of itself (Aryan: not Arya, Arye)
    own = {norm(x) for x in n.sp} if (n.curated and SOURCE[0] != "cur") else None
    for s in sp:
        if own is not None and norm(s) not in own:
            continue
        if s not in n.sp:
            n.sp.append(s)
        BY_SP.setdefault((SOURCE[0], s.lower(), n.g), n)
        if n.curated and SOURCE[0] == "cur":
            BY_KEY.setdefault((norm(s), n.g), n)
    n.comm |= kw.get("comm", set())
    n.cats |= kw.get("cats", set())
    n.groups |= kw.get("groups", set())
    n.usage = max(n.usage, kw.get("usage", 0))
    rank = {"t": 0, "c": 1, "m": 2}
    if rank.get(kw.get("style", "t"), 0) > rank[n.style]:
        n.style = kw["style"]
    if not n.meaning and kw.get("meaning"):
        n.meaning = kw["meaning"]
    if not n.src and kw.get("src"):
        n.src = kw["src"]
    if not n.sacred and kw.get("sacred"):
        n.sacred = kw["sacred"]
    if not n.iast and kw.get("iast"):
        n.iast = kw["iast"]


# ---------------------------------------------------------------- 1. curated names (they lead)
for fn in sorted(glob.glob(os.path.join(CUR, "modern_*.txt"))):
    for ln in open(fn, encoding="utf-8"):
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        f = ln.split("|")
        if len(f) < 5:
            print("bad line", fn, ln)
            continue
        sp = [s.strip() for s in f[0].split("/") if s.strip()]
        sp = list(dict.fromkeys(sp))
        g, comm, style, meaning = f[1].strip(), set(f[2].strip()), f[3].strip(), f[4].strip()
        extra = set((f[5] if len(f) > 5 else "").strip())
        cats = {"P", "S"} | ({"G"} if "G" in extra else set())
        for gg in (["M", "F"] if g == "U" else [g]):
            use = max(total(s, gg) for s in sp)
            n = find(sp, gg)
            if n:
                merge(n, sp, comm=comm, cats=cats, usage=use, style=style)
                if not n.curated:
                    n.meaning = meaning
                n.curated = True
            else:
                n = Name(sp, gg)
                n.comm, n.style, n.cats, n.meaning, n.usage, n.curated = comm, style, cats, meaning, use, True
                n.src = "Names in use today"
                register(n)
curated_count = len(ALL)

# ---------------------------------------------------------------- 2. Indic names
IND = read_lines_json(os.path.join(DATA, "names-indic.json"))
SOURCE[0] = "ind"
dropped = {"avoid": 0, "negative": 0, "long or rare": 0}
for r in IND:
    iast, g, ev, nl, sah, tg, direct, linked, meaning, who, where, abroad, babies = r
    if g not in ("M", "F"):
        continue
    t = tagset(tg)
    sp_map = spell.spellings(iast)
    std = list(sp_map.keys())
    short = [s for s, c in sp_map.items() if set(c) <= {"H"}]  # standard and Hindi short form
    used_sp = [s for s in abroad.split("|") if s] if abroad else []
    sp = list(dict.fromkeys(used_sp + short + [s for s, c in sp_map.items() if set(c) <= {"H", "A", "X", "T"}]))[:8]
    if not sp:
        continue
    comp = " + " in meaning
    syl = min(syllables(s) for s in (short or sp))
    # babies abroad count only for this gender, only for real Indian names (a Sanskrit word spelt like an
    # English name, Sam or Kit or Math, is not evidence), and only when this gender is not the rare one
    other = "F" if g == "M" else "M"
    bab = max([total(s, g) for s in used_sp] + [0])
    oth = max([total(s, other) for s in used_sp] + [0])
    abroad_ok = (bab >= 3 and bab * 3 >= oth and syl >= 2 and
                 (ev in ("L3", "L2", "W") or (ev == "MW" and bool(t & T_PERSON))))
    babies = bab if abroad_ok else 0
    # 'common in India' (Wikidata) is per spelling, not per gender or meaning: trust it only for a
    # real name (sacred list, modern list or a person in the texts), of two syllables or more, and
    # not when the spelling is mostly given to the other gender abroad (Savita, Tara for boys)
    india_ok = (bool(t & (T_INDIA | T_MODERN)) and syl >= 2 and not (oth >= 10 and oth > 3 * bab) and
                (ev in ("L3", "L2", "W") or bool(t & T_PERSON) or bool(t & T_MODERN)))
    used = abroad_ok or india_ok
    kind = avoid_kind(iast, sp)
    if kind == "X" or (tagset(direct) & FIG_AVOID):
        dropped["avoid"] += 1
        continue
    negative = bool(t & T_NEG)
    fierce = (kind == "G" or bool(t & T_FIERCE)) and syl <= 4
    arts = (bool(t & T_STAGE) and 2 <= syl <= 4) or (iast.endswith(BEAUTY_END) and syl <= 5 and not negative)
    cats = set()
    if used and kind != "G":
        cats |= {"P", "S"}
    elif (not negative and not comp and 2 <= syl <= 3 and kind != "G" and not (t & T_LOVE) and ev in ("L3", "W")
          and {GROUP[x] for x in t} & GOOD_GROUPS):
        cats |= {"P", "S"}  # traditional: a verified sacred-list name, short, with a positive meaning
    if fierce and not negative:
        cats.add("G")
    if arts and not negative and syl <= 5 and not cats & {"P"}:
        cats.add("S")
    if not cats and ev in ("L3", "L2") and not negative and nl >= 1:
        cats.add("D")
    if not cats:
        dropped["negative" if negative else "long or rare"] += 1
        continue
    rec = max([recent(s) for s in sp] + [0])
    style = "m" if (t & T_MODERN or rec >= 30) else "c" if used else "t"
    comm = {T_FAITH[x] for x in t if x in T_FAITH} or {"h"}
    groups = {G2C[GROUP[x]] for x in t if GROUP[x] in G2C}
    src = ("Used by families in the UK / Canada (%d babies)" % babies) if babies else (
        "Common given name in India" if t & T_INDIA else "")
    sacred = clip(where, 90) if where else ""
    m = clip(meaning, 120)
    if not m and who:
        m = clip(who, 120)
    n = find(sp, g)
    if n:
        merge(n, sp, comm=comm, cats=cats, usage=babies, style=style, meaning=m, src=src, groups=groups,
              sacred=sacred, iast=iast)
        if "D" in n.cats and n.cats - {"D"}:
            n.cats.discard("D")
        if kind == "G":
            n.dark = True
    else:
        n = Name(sp, g)
        n.comm, n.cats, n.usage, n.style, n.meaning, n.src, n.groups, n.sacred, n.iast = (
            comm, cats, babies, style, m, src, groups, sacred, iast)
        n.dark = kind == "G"
        register(n)

# ---------------------------------------------------------------- 3. Muslim, Christian, Jewish, Parsi, Sikh, Western
WOR = read_lines_json(os.path.join(DATA, "names-world.json"))
SOURCE[0] = "wor"
for r in WOR:
    sps, g, tg, direct, linked, meaning, babies = r
    sp = [s for s in sps.split("|") if s]
    # the source lists related names as variants (Aryan, Aryeh, Ary): keep true spellings of the first one
    sp = [x for x in sp if norm(x) == norm(sp[0])][:8] if sp else sp
    t = tagset(tg)
    for gg in (["M", "F"] if g == "U" else [g] if g in ("M", "F") else []):
        syl = min(syllables(s) for s in sp)
        b = max(total(s, gg) for s in sp) if g == "U" else babies
        used = b > 0 or bool(t & T_INDIA)
        negative = bool(t & T_NEG)
        if negative:
            dropped["negative"] += 1
            continue
        cats = {"P", "S"} if used else set()
        if t & T_FIERCE and syl <= 4:
            cats.add("G")
        if not cats:
            dropped["long or rare"] += 1
            continue
        rec = max([recent(s) for s in sp] + [0])
        style = "m" if rec >= 30 else "c" if used else "t"
        # long Arabic compounds (Jalaluddin, Rayadevaraya) are not modern however common
        if syllables(sp[0]) >= 4 and style == "m" and rec < 300:
            style = "c"
        comm = {T_FAITH[x] for x in t if x in T_FAITH} or {"w"}
        groups = {G2C[GROUP[x]] for x in t if GROUP[x] in G2C}
        src = ("Used by families in the UK / Canada (%d babies)" % b) if b else ""
        n = find(sp, gg)
        if n:
            merge(n, sp, comm=comm, cats=cats, usage=b, style=style, meaning=clip(meaning, 120), src=src, groups=groups)
        else:
            n = Name(sp, gg)
            n.comm, n.cats, n.usage, n.style, n.meaning, n.src, n.groups = comm, cats, b, style, clip(meaning, 120), src, groups
            register(n)

# ---------------------------------------------------------------- 4. tidy and write
# dictionary glosses carry grammar notes and odd senses ("a mare,, Sch."): keep only plain senses
JUNK = re.compile(r"Sch\.|Nom\.|Caus\.|Desid\.|Intens\.|˚|See p\.|\bcf\.|\bnom\.|\bacc\.|\bgen\.|\bvoc\.|\bind\.|"
                  r"\bL\.|\bW\.|\bMBh\.|\bR\.|\bVP\.|\bRV\.|\bib\.|\bwk\.|\bKathās\.|\bVarBṛS\.|"
                  r"vulva|penis|mare\b|buttermilk|1/60|semen|testicle|urine|excrement|corpse|\bdung\b|\bpudend|"
                  r"\bsexual|\bcoitus|\bharlot|prostitut|\bgamble|\bpiling up|\bn\. |\bm\. |\bf\. |\bmfn\.|‘‘|’’", re.I)


def clean_gloss(g, many=3):
    out = []
    for seg in re.split(r";\s*", g.replace(",,", ",").replace(",;", ";")):
        seg = re.sub(r"\bN\. of\b", "name of", seg)
        seg = re.sub(r"\bName of\b", "name of", seg)
        seg = re.sub(r"\([^)]{25,}\)?", "", seg)
        seg = re.sub(r"\s+", " ", seg).strip(" ,;:.…")
        if not seg or seg.startswith("-") or JUNK.search(seg) or len(seg) > 70:
            continue
        if seg.lower() not in (x.lower() for x in out):
            out.append(seg)
        if len(out) >= many:
            break
    return "; ".join(out)


def clean_meaning(m):
    if not m:
        return ""
    if " + " in m:
        parts = []
        for p in m.rstrip("…").split(" + "):
            mm = re.match(r"\s*([^‘]+?)\s*‘(.*)’?\s*$", p)
            if mm:
                gl = clean_gloss(mm.group(2).rstrip("’").split(",")[0], 1)
                parts.append(mm.group(1) + (" (" + gl + ")" if gl else ""))
            else:
                parts.append(p.strip())
        return "from " + " + ".join(parts)
    return clean_gloss(m.rstrip("…"))


GOOD_MEANING = {}
for n in ALL:
    if n.curated and n.meaning:
        for s in n.sp:
            GOOD_MEANING.setdefault(norm(s), n.meaning)
out = []
for n in ALL:
    if not n.curated:
        good = next((GOOD_MEANING[norm(s)] for s in n.sp if norm(s) in GOOD_MEANING), "")
        n.meaning = good or clean_meaning(n.meaning)
    if not n.cats:
        continue
    # long names are never 'modern'; four or more syllables without real use are devotional only
    syl = min(syllables(s) for s in n.sp)
    if syl >= 4 and n.style == "m" and not n.curated:
        n.style = "c"
    if n.dark and not n.curated:
        n.cats -= {"P"}
        if syl <= 4:
            n.cats.add("G")
    if syl >= 5 and not n.curated and n.usage < 20 and "P" in n.cats:
        n.cats -= {"P"}
        n.cats.add("D") if not n.cats else None
    # most-used spelling first (curated order wins)
    if not n.curated:
        n.sp.sort(key=lambda s: -total(s, n.g))
    cats = "".join(c for c in "PSGD" if c in n.cats)
    out.append([n.sp[0], "|".join(n.sp[:8]), n.g, "".join(sorted(n.comm)), n.style, cats, syl, n.meaning,
                n.src, n.usage, "".join(sorted(n.groups)), n.sacred, n.iast, 1 if n.curated else 0])
out.sort(key=lambda x: (x[0].lower(), x[2]))


def write(name, obj):
    js = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    lines = js if not isinstance(obj, list) else "[\n" + ",\n".join(
        json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in obj) + "\n]"
    open(os.path.join(DATA, name + ".json"), "w", encoding="utf-8", newline="\n").write(lines)
    open(os.path.join(DATA, name + ".js"), "w", encoding="utf-8", newline="\n").write(
        "window.NAMEDATA=window.NAMEDATA||{};window.NAMEDATA[" + json.dumps(name) + "]=" + lines + ";\n")


write("directory", out)

# ---------------------------------------------------------------- brands
brands, cat = [], None
for fn in sorted(glob.glob(os.path.join(CUR, "brand_genres_*.txt"))):
    for ln in open(fn, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if not ln.strip():
            continue
        if ln.startswith("# "):
            cat = {"c": ln[2:].strip(), "s": []}
            brands.append(cat)
            continue
        f = [x.strip() for x in ln.split("|")]
        if len(f) < 2 or cat is None:
            continue
        names = [x.strip() for x in f[1].split(",") if x.strip()]
        words = [x.strip() for x in (f[2] if len(f) > 2 else "").split(",") if x.strip()]
        ends = [x.strip() for x in (f[3] if len(f) > 3 else "").split(",") if x.strip() and not x.strip().startswith("(")]
        if not names or names[0].startswith("screen names"):
            continue
        cat["s"].append([f[0], names, words, ends])
write("brands", brands)

# ---------------------------------------------------------------- creator handles
creator, sec = {"themes": []}, None
for ln in open(os.path.join(CUR, "creator_words.txt"), encoding="utf-8"):
    ln = ln.strip()
    if not ln or ln.startswith("#"):
        continue
    m = re.match(r"^\[(\w+)\]$", ln)
    if m:
        sec = m.group(1)
        creator.setdefault(sec, [])
        continue
    def words(t):
        out = []
        for w in t.split(","):
            w = w.strip()
            if w and re.fullmatch(r"[A-Za-z]+", w) and w.lower() not in (x.lower() for x in out):
                out.append(w)
        return out
    if sec == "themes":
        tid, lab, ws = [x.strip() for x in ln.split("|", 2)]
        creator["themes"].append([tid, lab, words(ws)])
    elif sec:
        creator[sec] += [w for w in words(ln) if w not in creator[sec]]
write("creator", creator)

# ---------------------------------------------------------------- report
from collections import Counter
cc = Counter()
for x in out:
    for c in x[5]:
        cc[c] += 1
st = Counter(x[4] for x in out if "P" in x[5])
nsp = sum(len(x[1].split("|")) for x in out)
subs = sum(len(c["s"]) for c in brands)
bn = sum(len(s[1]) + len(s[2]) * max(1, len(s[3])) for c in brands for s in c["s"])
print(f"curated names: {curated_count}")
print(f"directory: {len(out)} names, {nsp} spellings; categories {dict(cc)}; personal by style {dict(st)}")
print(f"left out: {dropped}")
print(f"creator words: {sum(len(t[2]) for t in creator['themes'])} in {len(creator['themes'])} themes; " + ", ".join(f"{k} {len(v)}" for k, v in creator.items() if k != "themes"))
print(f"brands: {len(brands)} fields, {subs} sub-genres, about {bn} ready and combined names")
