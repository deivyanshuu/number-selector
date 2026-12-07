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
                 "dark", "region")

    def __init__(self, sp, g):
        self.sp, self.g = list(sp), g
        self.comm, self.style, self.cats = set(), "t", set()
        self.meaning, self.src, self.usage, self.groups = "", "", 0, set()
        self.curated, self.iast, self.sacred, self.dark = False, "", "", False
        self.region = ""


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
IND_SP = set()   # every spelling of an Indic name, kept or not: tells the register step a name is Indian
for r in IND:
    iast, g, ev, nl, sah, tg, direct, linked, meaning, who, where, abroad, babies = r
    if g not in ("M", "F"):
        continue
    t = tagset(tg)
    sp_map = spell.spellings(iast)
    std = list(sp_map.keys())
    short = [s for s, c in sp_map.items() if set(c) <= {"H"}]  # standard and Hindi short form
    used_sp = [s for s in abroad.split("|") if s] if abroad else []
    IND_SP.update(x.lower() for x in list(sp_map.keys()) + used_sp)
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
    elif (not negative and not comp and 2 <= syl <= 4 and kind != "G" and not (t & T_LOVE) and ev in ("L3", "L2", "W")
          and {GROUP[x] for x in t} & GOOD_GROUPS and len(sp[0]) <= 11):
        cats |= {"P", "S"}  # traditional: a verified sacred-list name, not long, with a positive meaning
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

# ---------------------------------------------------------------- 3b. names used in India
# (the UK / Canada registers are no longer a source of names: only of the counts some earlier steps use)
WMEAN = json.load(open(os.path.join(WORK, "world_meanings.json"), encoding="utf-8"))
SIKH_END = re.compile(r"(preet|jot|deep|leen|jeet|inder|winder|want|meet|noor|kirat|bir|vir)$")
# names with no recorded origin: guess Hindu / Muslim / Sikh / Western from how the name is spelt, with letter
# patterns learnt from the names whose community is known (a small naive Bayes on letter triples)
import math
from collections import Counter
NB_CLS = {"h": "h", "m": "m", "s": "s", "w": "w", "c": "w", "e": "w"}
nb_cnt, nb_tot, nb_docs = {}, Counter(), Counter()
def tri(w):
    w = "^" + w.lower() + "$"
    return [w[i:i + 3] for i in range(len(w) - 2)]
for n0 in ALL:
    cl = {NB_CLS[c] for c in n0.comm if c in NB_CLS}
    if len(cl) != 1 or "P" not in n0.cats:
        continue
    cl = cl.pop()
    nb_docs[cl] += 1
    for sp0 in n0.sp[:2]:
        for t3 in tri(sp0):
            nb_cnt.setdefault(cl, Counter())[t3] += 1
            nb_tot[cl] += 1
NB_V = len({t3 for c in nb_cnt.values() for t3 in c})
def guess_comm(w, thr=0.97):
    if not nb_docs:
        return None
    sc = {}
    for cl in nb_docs:
        lp = math.log(nb_docs[cl] / sum(nb_docs.values()))
        for t3 in tri(w):
            lp += math.log((nb_cnt[cl][t3] + 1) / (nb_tot[cl] + NB_V))
        sc[cl] = lp
    best = max(sc, key=sc.get)
    mx = sc[best]
    pr = math.exp(mx) / sum(math.exp(v) for v in sc.values()) if mx > -700 else 1.0
    z = sum(math.exp(v - mx) for v in sc.values())
    return best if 1 / z >= thr else None
INDIC_ORG = ("sanskrit", "hindi", "indic", "tamil", "telugu", "bengali", "punjabi", "gujarati", "marathi")
MUSLIM_ORG = ("arabic", "persian", "urdu", "turkish")
RUDE_REG = re.compile(r"fuck|shit|cunt|porn|nazi|hitler|slut|whore|piss|sex|bitch|bastard|satan|lucifer|devil|"
                      r"cocaine|heroin|weed|vodka|whisk|beer|gun|bomb|kill|^ass|ass$|^dick|^cock|^poo|^pee|^fart")
# words that are never a person's name on their own (God's name, a faith, a title)
NOT_NAMES = {"allah", "allahu", "muslim", "muslima", "islam", "quran", "bab", "babu", "baba", "bibi", "begum", "sahib",
             "god", "jesus", "christ", "hindu", "sikh", "khalsa", "guru", "rabbi", "imam", "mullah", "sheikh", "sultan",
             "lord", "saint", "prophet", "yhwh", "jehovah", "yahweh", "elohim", "satan", "lucifer"}
def plausible(k):
    """a rarely given name: no rude word, sayable, not too long"""
    return (k not in NOT_NAMES and not RUDE_REG.search(k) and re.search(r"[aeiouy]", k) and not re.search(r"(.)\1\1", k)
            and not re.search(r"[^aeiouy]{4}", k) and syllables(k) <= 4)
# ---------------------------------------------------------------- names used in India (electoral-roll counts)
# work/india_clean.json is made by india_names.py from the naampy table (every state and territory with rolls:
# North East, South, the islands …). A name already in the directory takes the Indian count, regions and states;
# a name not yet in it is added when it leans clearly to one gender (a surname in the first-name column is used
# by men and women alike) and, for Maharashtra / Gujarat-only words, never (often surnames there).
INDIA = json.load(open(os.path.join(WORK, "india_clean.json"), encoding="utf-8"))
SOURCE[0] = "india"
def nk(s0):
    """norm() keeps Keshav = Keshava; for the rolls the final vowel must agree (Habiba is not Habib)"""
    return norm(s0) + ("~a" if s0.lower()[-1] in "aeiouy" else "")


NORM_INDEX = {}
for n0 in ALL:
    for s0 in n0.sp:
        NORM_INDEX.setdefault((nk(s0), n0.g), n0)
PRE_INDEX = dict(NORM_INDEX)   # names in the directory before this step
IN_COUNT = {}
REG_ORDER = "NCEXWSI"
STATE_SHORT = {"Andaman & Nicobar": "the Andaman & Nicobar Islands"}
# community of a name seen only in the rolls: naming customs first, then the spelling guess. A name of the North
# East or the islands with no clear custom stays "Other Indian": the rolls say where a name is used, not the faith.
MUSLIM_CUE = re.compile(r"(uddin|udeen|udheen|uddeen|ullah|ulla$|unnisa|unnissa|unisa|beevi|beebi|begum|khatoon|"
                        r"khatun|^abdu|^mohamm|^muhamm|^moham|^syed|^sayy|(?<=[a-z]{4})bi$|kutty$(?<=assankutty)|"
                        r"^(abu|ali|ahm|ash|faiz|fakh|fari|fath|haf|hami|has|hus|ibr|ism|jam|kha|mehb|mujt|must|naz|"
                        r"nus|raf|ras|rehm|rahm|saj|sha[bhm]|sul|tah|tas|zak|zub|zul)[a-z]*(an|ar|at|ir|im|iq|eem|ida|"
                        r"ina|iya|ana|eena|eeda|eem|ul|ood|ood)$)")
SOUTH_HINDU = re.compile(r"(amma|ayya|aiah|appa|appan|swamy|swami|samy|lingam|raju|murthy|moorthy|reddy|velu|"
                         r"selvan|selvi|kumaran|krishnan|narayanan|nathan|devan|lakshmi|ramaiah|eswari|iswari|"
                         r"esh|endra|endran|anand|prakash|kanta|latha|vathi|mani|priya|rani|ammal|ammai|aiah|ulu)$")
XIAN_CUE = re.compile(r"^(joseph|thomas|mary|john|george|xavier|anthony|antony|francis|paul|peter|maria|rosa|"
                      r"kuria|kurian|eldho|elias|abraham|jacob|mathew|matthew|philip|sebastian|stephen|varghese|"
                      r"chacko|thresi|clara|lucy|annie|elsy|elsamma|gracy|daisy|jessy|jincy|jomon|josmon|"
                      r"sherin|tessy|mercy|molly|jolly|jaimon|benny|bincy|sojan|roy|jose|jaison|jijo|jibin|jobin|"
                      r"joby|justin|lijo|linto|bibin|margar|rosar|mariam|fernand|domin|agnes|celin|christ|"
                      r"susann|valenti|vincent|anton|augus|benedic|felix|isaac|moses|samuel|daniel|david)")
def india_comm(k, reg):
    if MUSLIM_CUE.search(k):
        return {"m"}
    if XIAN_CUE.search(k) and ("S" in reg or "X" in reg or "W" in reg):
        return {"c"}
    if SIKH_END.search(k) and "N" in reg:
        return {"s", "h"}
    if SOUTH_HINDU.search(k) and ("X" not in reg or "S" in reg):
        return {"h"}
    gc = guess_comm(k, 0.85)
    ne_only = reg and set(reg) <= {"X", "I"}
    if gc == "m" and not ne_only and guess_comm(k, 0.92) == "m":
        return {"m"}
    if gc == "s" and "N" in reg:
        return {"s", "h"}
    if gc == "h" and not ne_only:
        return {"h"}
    return {"i"}
in_added = in_merged = 0
VCLASS = {"a": "a", "i": "i", "y": "i", "u": "u", "e": "e", "o": "o"}
def same_end(a, b):
    """Saba / Sabe are two names in the rolls' machine spellings: a spelling joins a name only when it ends the same way"""
    ea, eb = a.lower()[-1], b.lower()[-1]
    return VCLASS.get(ea, "c") == VCLASS.get(eb, "c") or (a.lower().endswith("ee") and eb == "i") or (b.lower().endswith("ee") and ea == "i")
for disp, sps, nf, nm, rec, regions, states, west_only in INDIA:
    tot = nf + nm
    sps = [x for x in sps if re.fullmatch(r"[A-Z][a-z]{2,13}", x)]
    if not sps:
        continue
    reg = "".join(sorted(regions, key=REG_ORDER.index))
    where = ", ".join(STATE_SHORT.get(x, x) for x in states)
    for g, c in (("F", nf), ("M", nm)):
        if c < 100:
            continue
        src = "Used in India: %s people%s" % (format(c, ","), (", most in " + where) if where else "")
        hit = None
        for s0 in sps:
            hit = NORM_INDEX.get((nk(s0), g))
            if hit:
                break
        if hit:
            if c * 5 < tot and not hit.curated:
                continue   # the other gender's name, rarely given to this one
            merge(hit, [s0 for s0 in sps if same_end(s0, hit.sp[0])], usage=c)
            if c >= IN_COUNT.get(id(hit), 0):   # the largest group of the rolls speaks for the name
                IN_COUNT[id(hit)] = c
                hit.src = src
            hit.region = "".join(sorted(set(hit.region) | set(reg), key=REG_ORDER.index))
            in_merged += 1
            continue
        # a name given to both women and men: kept where surnames are not written in the first-name column
        # (North, Centre, East, the islands: Tsering, Pema), never in the North East alone (Meitei and Tani clan
        # names stand there: Moirangthem, Laitonjam, Golom), never a clan name ending (Thangjam)
        unisex = (min(nf, nm) >= 0.25 * tot and tot >= 1000 and set(reg) & set("NCEI")
                  and not re.search(r"(bam|jam|ram|them|tham|sam|nam|dam|kham|pam|cham|lam)$", sps[0].lower()))
        if (c < 0.85 * tot and not unisex) or west_only:
            continue
        # a name the directory already holds for the other gender only (Habiba, Samira) is not added for this one
        # on a minority count: the rolls hold some slips
        other = "M" if g == "F" else "F"
        if c < 0.85 * tot and any(PRE_INDEX.get((nk(s0), other)) for s0 in sps):
            continue
        k = sps[0].lower()
        if avoid_kind(k, sps) or not plausible(k):
            continue
        comm = india_comm(k, reg)
        n = Name(sps, g)
        share = rec / tot if tot else 0
        n.comm, n.cats, n.usage = comm, {"P", "S"}, c
        n.style = "m" if share >= 0.6 else "t" if share < 0.2 else "c"
        n.src, n.region = src + (" · community guessed from the spelling" if comm != {"i"} else ""), reg
        register(n)
        for s0 in sps:
            NORM_INDEX.setdefault((nk(s0), g), n)
        in_added += 1
print(f"names used in India: {in_added} added, {in_merged} matched to names already in the directory")
# how many people have a name: India's voter rolls only (the UK / Canada baby counts no longer count, nor show)
uk_cleared = 0
for n0 in ALL:
    n0.usage = IN_COUNT.get(id(n0), n0.usage if n0.src.startswith("Used in India") else 0)
    if n0.src.startswith("Used by families in the UK") or n0.src.startswith("Popular in the UK"):
        n0.src = ""
        uk_cleared += 1
print(f"UK / Canada counts cleared from {uk_cleared} names")

# ---------------------------------------------------------------- 3c. given names recorded in Wiktionary
# Names that Wiktionary lists as a given name in an Indian, Muslim, Jewish or Parsi tradition, with no baby counts
# (Stuti, Savyasachi, Afsaneh). Biblical, Greek and Latin entries are left out: mostly people of old texts.
WRAW = json.load(open(os.path.join(WORK, "world_names_raw.json"), encoding="utf-8"))
WK_LANG = {"Arabic", "Sanskrit", "Hebrew", "Persian", "Malayalam", "Hindi", "Telugu", "Tamil", "Turkish", "Bengali",
           "Gujarati", "India", "Marathi", "Punjabi", "Urdu", "Hindustani", "Nepali", "Odia", "Iranian Persian",
           "Kannada", "Assamese"}
WK_COMM = {"hindu": "h", "muslim": "m", "sikh": "s", "christian": "c", "jewish": "e", "parsi": "p"}
wk_added = 0
for x in WRAW:
    g = x.get("g")
    if g not in ("M", "F") or x.get("lang") not in WK_LANG or "given name" not in (x.get("gloss") or ""):
        continue
    sp = [s0 for s0 in x.get("sp") or [] if re.fullmatch(r"[A-Z][a-z]{2,13}", s0)][:6]
    if not sp or not plausible(sp[0].lower()) or syllables(sp[0]) < 2 or re.match(r"[^aeiouy][^aeiouyhrlvw]", sp[0].lower()):
        continue
    # a spelling that is mostly the other gender's name abroad (Karen for a boy) would confuse
    if max(total(s0, "F" if g == "M" else "M") for s0 in sp) >= 50:
        continue
    if find(sp, g):
        continue
    if avoid_kind(sp[0].lower(), sp):
        continue
    comm = {WK_COMM[c0] for c0 in x.get("comm") or [] if c0 in WK_COMM} or {"w"}
    if x.get("lang") in ("Hebrew",):
        comm = {"e", "c"}
    n = Name(sp, g)
    n.comm, n.cats, n.usage, n.style = comm, {"P", "S"}, 0, "c"
    n.meaning = clip(x.get("m") or "", 120)
    n.src = "Given name recorded in Wiktionary (%s)" % x.get("lang")
    register(n)
    wk_added += 1
print(f"wiktionary given names added: {wk_added}")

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
# a boy's name keeps no spelling that is a girl's name in use, and the other way round (Kartik: not Kaarthika,
# Sameer: not Samira), and no spelling that reads as a rude English word (Anus for Anush)
GKEYS = {"M": set(), "F": set()}
CKEYS = {"M": set(), "F": set()}   # curated names: a curated spelling is lost only to another curated name
for n in ALL:
    if "P" in n.cats and n.g in GKEYS:
        GKEYS[n.g].update(nk(s0) for s0 in n.sp[:1])
        if n.curated:
            CKEYS[n.g].update(nk(s0) for s0 in n.sp[:1])
RUDE_SP = {"anus", "sex", "sexy", "porn", "rape", "kill", "dick", "cock", "piss", "shit", "fart", "butt", "bum",
           "nazi", "slut", "fuk", "fuck", "damn", "hell", "satan", "nude", "boob", "tit", "tits", "pee", "poo", "gay"}
for n in ALL:
    if n.g in GKEYS:
        oth = (CKEYS if n.curated else GKEYS)["F" if n.g == "M" else "M"]
        keep = [s0 for i, s0 in enumerate(n.sp) if i == 0 or (nk(s0) not in oth and s0.lower() not in RUDE_SP)]
        n.sp = keep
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
                n.src, n.usage, "".join(sorted(n.groups)), n.sacred, n.iast, 1 if n.curated else 0, n.region])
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
