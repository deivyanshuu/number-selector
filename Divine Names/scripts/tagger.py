"""Tag every name with the energy its name carries.

Tag kinds (see tagdata.GROUPS for the groups shown in the finder):
  meaning   from the dictionary senses of the name and of its members (Monier-Williams), from the
            hand-made synonym classes of curation.py, and from the Amarakośa synonym sets
  story     life-story tags of the figure the name designates (figures.py). A name that IS the figure
            or an epithet of it (Raghunandana, Jānakī, Śanaiścara) carries the figure's story
            ("direct"); a name only linked to a figure (son of Kṛṣṇa, Rāma-dāsa) carries the figure
            tag but not the story ("linked")
  role      what the name names in the texts (a king, a sage, an Apsaras, an Asura ...)
  astro     planets, nakshatras, months; and the nakshatra / rāśi of the name's first syllable
            (the avakahaḍā table used to choose a name letter)
  faith, origin, usage

Output: work/tags.json  (tag table, figure table)
        work/tagged.json  (per name: tags, direct figures, linked figures, display meaning)
"""
import json, os, re, sys, collections, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tagdata import GROUPS, CONCEPT_TEXT, ASTRO, NAKSHATRA, NAKSHATRA_LABEL, RASHI, MONTHS, COMMUNITY, ORIGIN, USAGE
from figures import STORY, F
from curation import FINALS, CONCEPTS, DEITY, DEMONS, HELD
from mwfull import load as mw_load, slp_iast
import amara

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
NFC = lambda s: unicodedata.normalize("NFC", s)

# ------------------------------------------------------------------ tag table
TAGS = {}


def addtag(i, label, group, parent=None):
    if i not in TAGS:
        TAGS[i] = {"l": label, "g": group, "p": parent}
    return i


GROUPS = dict(GROUPS)
GROUPS["synonyms"] = "Amarakośa synonym sets"

CONCEPT_RE = []
for line in CONCEPT_TEXT.strip().splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    i, lab, par, rx = line.split("|", 3)
    if par in GROUPS:
        addtag(i, lab, par)
    else:
        addtag(i, lab, TAGS[par]["g"], par)
    CONCEPT_RE.append((i, re.compile(rx, re.I)))
POSITIVE = {"joy", "love", "beauty", "virtue", "wisdom", "prosperity", "power", "strength", "light", "divine",
            "sound", "nature", "plants", "water", "earth", "wealth", "ritual"}

# tags named in curation.py / figures.py that are not concept ids
ALIAS_TAG = {
    "lord-of": "lord-of", "husband-of": "husband", "beloved-of": "beloved", "dear": "beloved", "child-of": "child",
    "origin": "born-of", "upholder": "bearer", "armed": "weapon", "beautiful-eyes": "eyes", "beautiful-face": "face",
    "giver": "generosity", "blessing": "grace", "banner-emblem": "banner", "abode-of": "home", "dweller": "home",
    "sacred-place": "pilgrimage", "devotee": "devotion", "revered": "worship", "worshipped": "worship", "praised": "fame",
    "embodiment": "form", "best": "excellence", "radiance": "light", "crowned": "crown", "crescent-moon": "moon",
    "strong-arms": "strength", "beautiful-body": "beauty", "throat": "form", "calm": "peace", "energy": "strength",
    "purification": "purity", "movement": "swiftness", "life-breath": "wind", "vastness": "infinite",
    "freedom": "liberation", "depth": "ocean", "stability": "steadfast", "kingship": "king", "steadfastness": "steadfast",
    "precious": "jewel", "rain": "cloud", "royalty": "king", "kundalini": "yoga", "underworld": "serpent",
    "guidance": "teacher", "destiny": "stars", "universal": "all-pervading", "emotion": "heart",
    "gentleness": "gentle", "sweetness": "sweetness", "Skanda": None, "Shiva": None, "Krishna": None, "Vishnu": None,
    "Garuda": "eagle", "good-fortune": "auspicious", "charm": "attractive", "eloquence": "speech",
    "learning": "knowledge", "glory": "fame", "preserver": "preserver", "destruction": "destruction",
    "fish": "fish", "justice": "dharma", "prophet-name": "prophet", "praise": "worship", "bull": "cow",
    "immortal": "immortal", "holy": "holy", "creator": "creator", "spring": "spring", "first": "first",
    "intellect": "intellect", "planet-saturn": "planet-saturn",
}


def canon(t):
    """A tag named anywhere -> concept id (or None)."""
    if t in TAGS: return t
    a = ALIAS_TAG.get(t, "?")
    if a is None: return None
    if a != "?" and a in TAGS: return a
    return None


for k, lab in STORY.items():
    addtag("s:" + k, lab, "story")

ROLES = [
    ("king", "Name of a king or prince in the texts", r"king|kings|prince|princes|monarch|chief|ruler|emperor|Cakra-vartin|Cakravartin"),
    ("queen", "Name of a queen or princess in the texts", r"queen|princess|princesses"),
    ("sage", "Name of a sage (Ṛṣi, Muni)", r"Ṛṣi|Ṛṣis|Muni|Munis|sage|sages|hermit|ascetic|seer|Brāhman|Brahman|preceptor|teacher|Ācārya|Maharṣi"),
    ("author", "Name of a poet or author", r"poet|poets|author|authors|grammarian|commentator|lexicographer|astronomer|physician|scholar|writer"),
    ("person", "Name of a person in the epics and Purāṇas", r"man|men|woman|women|Brāhmaṇa|warrior|hero|minister|merchant|son|daughter|wife|grandson"),
    ("deity", "Name of a god or goddess", r"god|goddess|deity|Deva|Devī|divinity"),
    ("demon", "Name of a demon (Asura, Rākṣasa, Daitya)", r"Asura|Asuras|Dānava|Dānavas|Daitya|Daityas|Rākṣasa|Rākṣasas|Rakṣas|Rākṣasī|Piśāca|demon|demons|evil spirit|goblin|fiend"),
    ("naga", "Name of a Nāga (serpent being)", r"Nāga|Nāgas|serpent-demon|serpent-king|serpent|snake-demon"),
    ("apsaras", "Name of an Apsaras (celestial dancer)", r"Apsaras|Apsarases|Surāṅganā|nymph|Kiṃ-narī|Kiṃnarī"),
    ("gandharva", "Name of a Gandharva or Vidyādhara (celestial musician)", r"Gandharva|Gandharvas|Gandharvī|Vidyā-dhara|Vidyādhara|Kiṃnara|Kiṃ-nara|Deva-gandharva"),
    ("yaksha", "Name of a Yakṣa (nature spirit, Kubera's people)", r"Yakṣa|Yakṣas|Yakṣī|Yakṣiṇī|Guhyaka"),
    ("attendant", "Name of an attendant of a deity (Gaṇa, Mātṛ, Yoginī)", r"Mātṛ|Mātṛs|Yoginī|Yoginīs|attendant|attendants|Gaṇa|Pārṣada|follower"),
    ("buddhist", "Buddhist figure (Buddha, Bodhisattva, Arhat)", r"Buddha|Buddhas|Bodhisattva|Bodhisattvas|Arhat|Pratyeka-buddha|Bhikṣu|Lokeśvara|Tathāgata"),
    ("jain", "Jaina saint (Jina, Tīrthaṃkara)", r"Jaina|Jina|Jinas|Arhat|Tīrthaṃkara|Tīrthakara|Sūri"),
    ("river", "Name of a holy river", r"river|rivers|stream"),
    ("mountain", "Name of a mountain", r"mountain|mountains|hill|peak"),
    ("place", "Name of a place or country", r"town|city|country|place|district|people|village|Tīrtha"),
    ("star", "Name of a star or Nakṣatra", r"star|stars|Nakṣatra|constellation|planet"),
    ("music", "Name of a rāga or metre", r"metre|Rāga|Rāgiṇī|Rāgas|Śruti|Mūrchanā|Tāla|melody|measure"),
    ("tree", "Name of a tree or plant", r"tree|plant|shrub|flower|creeper"),
    ("kaurava", "One of the hundred Kaurava brothers", r"(?!x)x"),
    ("prophet", "Prophet in the Bible or the Qur'ān", r"(?!x)x"),
    ("priest", "Priest in the Bible", r"(?!x)x"),
    ("judge", "Judge of Israel (Bible)", r"(?!x)x"),
    ("apostle", "Apostle or disciple of Jesus", r"(?!x)x"),
    ("99-names-attr", "One of the 99 names of God", r"(?!x)x"),
    ("guru", "Sikh Guru or saint", r"(?!x)x"),
]
GROUPS["role"] = "Role & calling"
for k, lab, _ in ROLES:
    addtag("r:" + k, lab, "role")
ROLE_RE = [(k, re.compile(r"^(?:" + rx + r")\b")) for k, lab, rx in ROLES]

# astro
for k, (lab, words) in ASTRO.items():
    addtag(k, lab, "astro")
for i, lab in enumerate(NAKSHATRA_LABEL):
    addtag("nk:%d" % i, "Nakṣatra " + lab + " (the name is the star)", "astro")
for i, (w, lab) in enumerate(MONTHS):
    addtag("mo:%d" % i, "Month of " + lab, "astro")

# name letter: avakahaḍā table, 4 syllables (padas) per nakshatra
PADA = """cu ce co la|li lu le lo|a i u e|o va vi vu|ve vo ka ki|ku gha ṅa cha|ke ko ha hi|hu he ho ḍa|ḍi ḍu ḍe ḍo|ma mi mu me|
mo ṭa ṭi ṭu|ṭe ṭo pa pi|pu ṣa ṇa ṭha|pe po ra ri|ru re ro ta|ti tu te to|na ni nu ne|no ya yi yu|ye yo bha bhi|bhu dha pha ḍha|
bhe bho ja ji|khi khu khe kho|ga gi gu ge|go sa si su|se so da di|du tha jha ña|de do ca ci""".replace("\n", "")
PADAS = [p.split() for p in PADA.split("|")]
assert len(PADAS) == 27 and all(len(p) == 4 for p in PADAS)
SYL = {}
for ni, ps in enumerate(PADAS):
    for pi, s in enumerate(ps):
        SYL[s] = (ni, ni * 4 + pi)
RASHI_LAB = [lab for _, lab in RASHI]
for i, lab in enumerate(NAKSHATRA_LABEL):
    addtag("nl:%d" % i, "Name letter for Nakṣatra " + lab + " (" + " ".join(PADAS[i]) + ")", "astro")
for i, lab in enumerate(RASHI_LAB):
    sy = [s for ni, ps in enumerate(PADAS) for pi, s in enumerate(ps) if (ni * 4 + pi) // 9 == i]
    addtag("rl:%d" % i, "Name letter for Rāśi " + lab + " (" + " ".join(sy) + ")", "astro")
addtag("nl:abhijit", "Name letter for Abhijit (ju je jo, counted in Makara)", "astro")
for ni, ps in enumerate(PADAS):
    for pi, s in enumerate(ps):
        addtag("ns:" + s, "Name syllable " + s.capitalize() + " (" + NAKSHATRA_LABEL[ni] + " pada " + str(pi + 1) + ", "
               + RASHI_LAB[(ni * 4 + pi) // 9].split(" (")[0] + ")", "astro", "nl:%d" % ni)

for k, lab in COMMUNITY.items():
    addtag("c:" + k, lab, "faith")
ORIGIN = dict(ORIGIN)
ORIGIN.update({"biblical": "Biblical (Hebrew, Aramaic or Greek)", "coptic": "Coptic / Egyptian", "english": "English",
               "european": "European", "germanic": "Germanic (Old English, German, Norse)",
               "celtic": "Celtic (Irish, Welsh, Scottish)"})
for k, lab in ORIGIN.items():
    addtag("o:" + k, lab, "origin")
for k, lab in USAGE.items():
    addtag("u:" + k, lab, "usage")

# ------------------------------------------------------------------ figures
FIGS = {}          # figure tag id -> {"l", "story", "traits", "faith", "kind", "auto"}
ALIAS = {}         # normalised name -> figure tag id


def fnorm(s):
    s = NFC(s).replace("-", "").replace("’", "'").strip(" .,;")
    s = re.sub(r"^the (god|goddess) (of )?", "", s, flags=re.I)
    return s.lower()


for key, f in F.items():
    tid = "f:" + key
    story = ["s:" + s for s in f["story"]]
    traits = [canon(t) for t in f["traits"]]
    FIGS[tid] = {"l": f["label"], "story": story, "traits": [t for t in traits if t], "faith": f["faith"],
                 "kind": f["kind"], "auto": False}
    addtag(tid, f["label"], "figure")
    for k in f["keys"] + [key]:
        ALIAS.setdefault(fnorm(k), tid)
STEM_FIG = collections.defaultdict(set)
for key, f in F.items():
    for s in f["stems"]:
        STEM_FIG[s].add("f:" + key)
for dk, stems in DEITY.items():
    tid = ALIAS.get(fnorm(dk))
    if tid:
        for s in stems: STEM_FIG[s].add(tid)
ALIAS.update({"sun": "f:Sūrya", "moon": "f:Candra", "lakṣmi": "f:Lakṣmī", "kuvera": "f:Kubera", "rudraśiva": "f:Śiva",
              "śivarudra": "f:Śiva", "viṣṇukṛṣṇa": "f:Kṛṣṇa", "mahādeva": "f:Śiva", "devī": "f:Durgā",
              "the god of love": "f:Kāmadeva", "love": "f:Kāmadeva", "wind": "f:Vāyu", "water (varuṇa)": "f:Varuṇa",
              "nṛsiṃha": "f:Narasiṃha", "veṅkaṭeśa": "f:Veṅkaṭeśvara", "lalitā": "f:Lalitā", "śakti": "f:Durgā",
              "gautama": "f:Buddha", "tathāgata": "f:Buddha", "jina": "f:Mahāvīra", "kārttikeya": "f:Subrahmaṇya",
              "skanda": "f:Subrahmaṇya", "hanumat": "f:Hanumān", "kāma": "f:Kāmadeva", "dharma": "f:Yama",
              "śaṃkarācārya": "f:Ādi Śaṅkara", "bṛhaspati": "f:Bṛhaspati"})
NOT_FIG = {"ṛṣi", "asura", "dānava", "nāga", "apsaras", "bodhisattva", "daitya", "rākṣasa", "gandharva", "muni", "yakṣa",
           "mātṛ", "arhat", "vidyādhara", "jaina", "surāṅganā", "yoginī", "rakṣas", "avasarpiṇī", "manvantara", "viśve",
           "rākṣasī", "devāḥ", "devaputra", "sūri", "veda", "śaiva", "kiṃnarī", "devagandharva", "sūtra", "gandharvī",
           "mantra", "cakravartin", "buddha?", "brāhman", "brāhmaṇa", "śūdra", "kṣatriya", "vaiśya", "rāga", "rāgiṇī",
           "nakṣatra", "muhūrta", "tithi", "dhruvaka", "lokeśvara", "bala", "piśāca", "guhyaka", "gaṇa", "vasu", "rudra?",
           "āditya?", "marut", "dāsa", "dasyu", "pitṛ", "kalpa", "yuga", "purāṇa", "upaniṣad", "tantra", "smṛti"}


def fig_of(name, make=False, min_n=0):
    """figure tag for a name used in MW references / deity lists (or None)."""
    k = fnorm(name)
    if not k or "˚" in k or k in NOT_FIG or not name[:1].isupper() and not name.startswith("the "):
        return None
    if k in ALIAS: return ALIAS[k]
    if not make: return None
    tid = "f:" + NFC(name.replace("the goddess ", "").replace("the god ", ""))
    if tid not in FIGS:
        FIGS[tid] = {"l": NFC(name.replace("the goddess ", "").replace("the god ", "")), "story": [], "traits": [],
                     "faith": "", "kind": "", "auto": True}
        addtag(tid, FIGS[tid]["l"], "figure")
    ALIAS[k] = tid
    return tid


# ------------------------------------------------------------------ dictionary senses
MW = None
_sense_cache = {}
LEX = re.compile(r"^(?:(?:m|f|n|mfn|mf|ind|du|pl|cf|ifc)\.\s*|mf\([^)]*\)n?\.?\s*)+")
ETYM = re.compile(r"\((?:prob|perhaps|fr|cf|said|lit|accord|=|in comp|ifc|esp|also|in this sense|for \d|see|Comm|sc)[^()]*\)\s*", re.I)
BAD_SENSE = re.compile(r"^(?:see|=|id\.|v\.l\.|cf\.|du\.|pl\.)|\ba kind of\b|\ba species of\b|\bpartic(?:ular|\.)|\(in (?:gram|rhet|astron|arithm|dram|mus|med|phil|log|prosody|geom|math|Sāṃkhya|Vedānta|Nyāya)\.?\)|\bmetre\b|\bmeasure of|\bthe number\b|\bthe mark of|\bthe letter\b|\bthe root\b|\bthe syllable\b|\bwk\.|\bwork\b|\bmonth\b.*\bday\b|\bsuffix\b|\bpoison\b.*\bkind|\bin Vedic\b|^a patr\b|^patr\.|^a metron|\bhalf of the (?:lunar )?month|\blunar day|\bspirituous|\bliquor", re.I)
NAMEISH = re.compile(r"^\(?of\b|\ba class of\b|^cl\. ?\d|\bN\. of\b|\b(?:son|daughter|wife|child|father|mother|brother|sister|pupil) of [A-ZĀĪŪṚṢŚ]")
FIERCE ={t for t, v in TAGS.items() if v["g"] == "fierce"}


def world_tag_text(m):
    """The part of a world name's meaning that describes the name itself. Notes about bearers ('the Prophet's
    daughter', 'a hill near Mecca', 'the gate of Paradise for those who fast'), cross-references and
    parentheses are left out, and 'the Roman war god' is read as 'war'."""
    m = m or ""
    m = re.sub(r"\s*\(Easton\)$", "", m)
    m = re.sub(r"\([^()]*\)", "", m)
    m = re.sub(r"\bthe (?:Roman|Greek) (\w+ )?(?:god|goddess)\b", lambda x: (x.group(1) or "").strip(), m)
    m = re.sub(r"[^;]*?\bforms? of [^;‘]*?‘([^’]+)’", lambda x: x.group(1), m)
    parts = re.split(r";|\s+—\s+", m)
    keep = [x for x in parts if not re.search(r"\b(Prophet|companion|caliph|wife|daughter|mother|father of|uncle|"
                                                r"granddaughter|name of|the name|hill|gate|Mecca|sura|saint|St |Magi|"
                                                r"(?:short|pet|Arabic|Turkish|Greek|Scandinavian|Swahili) form|form of|"
                                                r"variant|forms of|first letter|minister|martyr|Imam|island|sea\b)", x)]
    return "; ".join(keep).strip()


def gloss_tags(text):
    return {i for i, r in CONCEPT_RE if r.search(text)}


def clean_sense(g):
    g = NFC(g)
    g = re.sub(r"\[[^\]]*\]", "", g)
    g = LEX.sub("", g).strip(" ,;")
    g = ETYM.sub("", g)
    g = re.sub(r"^\(?(?:as|ā|am|ī|ā/|i|u|ās|au|an)\)?,\s*(?:[mfn]\.\s*)?", "", g)
    g = re.sub(r"^(?:and|or),?\s*(?:[mfn]\.\s*)+", "", g)
    g = re.sub(r"\s*\(\s*\)|;\s*;|&c\.?|\s+,", lambda m: "" if m.group(0).strip() in ("()", "&c.", "&c") else ",", g)
    g = re.sub(r"\s+", " ", g).strip(" ,;:")
    return g


def short(g, n=70):
    g = re.sub(r"\s*\((?:[^()]|\([^()]*\))*\)", "", g)
    g = re.split(r";", g)[0].strip(" ,")
    if len(g) <= n: return g
    cut = g[:n].rsplit(",", 1)[0]
    return cut if len(cut) > 12 else g[:n].rsplit(" ", 1)[0] + "…"


def senses_of(stem, gender):
    """Word senses of a Sanskrit stem, best first: [(text, tags, idx, score)]."""
    key = (stem, gender)
    if key in _sense_cache: return _sense_cache[key]
    out = []
    for idx, s in enumerate(MW.get(stem, [])[:24]):
        if s["name"]: continue
        g = clean_sense(s["g"])
        if len(g) < 3 or g.lower().startswith(("see ", "= ", "id.", "v.l.", "cf.", "of ")): continue
        if NAMEISH.search(g[:60]): continue
        tags = gloss_tags(short(g, 140))
        lex = s["lex"]
        bad = bool(BAD_SENSE.search(g))
        pos = len([t for t in tags if TAGS[t]["g"] in POSITIVE])
        gm = (gender == "M" and lex.startswith("m")) or (gender == "F" and lex.startswith("f")) or "mfn" in lex or "mf(" in lex
        score = 2 * pos + (1.5 if not out else 0) + (1 if len(out) < 3 else 0) + (0.5 if gm else 0) - (4 if bad else 0) - len(g) / 300
        out.append([g, tags, len(out), score, bad])
    _sense_cache[key] = out
    return out


def best_senses(stem, gender, k=2):
    ss = senses_of(stem, gender)
    if not ss: return []
    first = [s for s in ss if not s[4]][:1]
    rest = [s for s in ss if not s[4] and s not in first and s[3] > 1.0
            and any(TAGS[x]["g"] in POSITIVE for x in s[1])]
    top = first + sorted(rest, key=lambda s: -s[3])[:k - 1]
    return sorted(top, key=lambda s: s[2])


def sense_tags(sel):
    t = set()
    for g, tags, idx, sc, bad in sel:
        for x in tags:
            if x in FIERCE and idx != 0: continue
            t.add(x)
    return t


# names senses -> direct figures, roles
NAME_OF = re.compile(r"^(?:(?:m|f|n|mfn|mf|du|pl)\.\s*)*(?:\([^)]*\)\s*,?\s*)?(?:‘[^’]*’,?\s*)?(?:(?:N\.|ep\.)\s*)?of\s+(.*)$")
CAPNAME = re.compile(r"((?:the (?:god|goddess) )?[A-ZĀĪŪṚṜḶṢŚṆṬḌÑṄ][\w\-āīūṛṝḷṅñṭḍṇśṣṃḥĀĪŪṚṢŚṆṬḌ]*)")


def names_info(names):
    """MW name senses -> (direct figure ids, linked figure ids, roles, kaurava)"""
    direct, linked, roles = set(), set(), set()
    for n in names:
        n = NFC(n).strip()
        m = NAME_OF.match(n)
        if not m: continue
        rest = m.group(1).strip()
        low = rest[:60]
        if re.match(r"(?:a|an|one|two|various|sev\.|several|another|the|two|some|certain)\b", low):
            body = re.sub(r"^(?:a|an|one of the|one of|two|various|sev\.|several|another|some|certain)\s+", "", low)
            body = re.sub(r"^(?:celebrated|famous|great|mythical|well-known|Vedic|legendary|female|male|holy|divine|princely|royal|Buddhist|Jaina|Jain|son|daughter)\s+", "", body)
            for k, r in ROLE_RE:
                if r.match(body): roles.add(k); break
            if re.search(r"sons? of Dhṛtarāṣṭra", rest): roles.add("kaurava")
            for nm in re.findall(r"\bof ([A-ZĀĪŪṚṢŚ][^\s,;.()']+)", rest):
                f = fig_of(nm)
                if f: linked.add(f)
            continue
        # "N. of Śiva", "N. of Viṣṇu or Kṛṣṇa", "of the goddess Durgā"
        cm = CAPNAME.match(rest)
        if not cm: continue
        nm = cm.group(1)
        after = rest[len(nm):len(nm) + 4]
        if after.startswith(("'s", "’s")) or after.startswith(("-", "ā")):
            f = fig_of(nm)
            if f: linked.add(f)
            continue
        f = fig_of(nm, make=False)
        if f: direct.add(f)
        for nm2 in re.findall(r"\bor (?:the (?:god|goddess) )?([A-ZĀĪŪṚṢŚṆṬḌ][\w\-āīūṛṝḷṅñṭḍṇśṣṃḥ]+)", rest[:80]):
            f = fig_of(nm2)
            if f: direct.add(f)
    return direct, linked - direct, roles


# ------------------------------------------------------------------ name letter
VOWELS = ["ai", "au", "ā", "a", "ī", "i", "ū", "u", "ṛ", "ṝ", "ḷ", "e", "o"]
CONS = ["kṣ", "jñ", "kh", "gh", "ch", "jh", "ṭh", "ḍh", "th", "dh", "ph", "bh", "k", "g", "ṅ", "c", "j", "ñ", "ṭ",
        "ḍ", "ṇ", "t", "d", "n", "p", "b", "m", "y", "r", "l", "v", "ś", "ṣ", "s", "h", "ḻ"]
VMAP = {"a": "a", "ā": "a", "i": "i", "ī": "i", "u": "u", "ū": "u", "e": "e", "ai": "e", "o": "o", "au": "o",
        "ṛ": "i", "ṝ": "i", "ḷ": "i"}
CMAP = {"kṣ": "k", "jñ": "j", "ś": "s", "ḻ": "l", "kh": "kh", "ch": "cha"}


def first_syllable_iast(w):
    w = NFC(w.lower()).replace("'", "")
    i, cons = 0, None
    while i < len(w):
        for c in CONS:
            if w.startswith(c, i):
                if cons is None: cons = c
                i += len(c); break
        else:
            break
    for v in VOWELS:
        if w.startswith(v, i):
            vv = v; break
    else:
        return None
    if cons is None:
        if vv == "ṛ": return ("r", "i")
        return ("", VMAP[vv])
    if cons == "r" and False: pass
    c = CMAP.get(cons, cons)
    if c == "cha": c = "ch"
    return (c, VMAP[vv])


VORD = ["a", "i", "u", "e", "o"]
BY_CONS = collections.defaultdict(list)
for s, (ni, gi) in SYL.items():
    c = s[:-1] if s[-1] in "aiueo" else s
    v = s[-1] if s[-1] in "aiueo" else "a"
    if s in ("a", "i", "u", "e", "o"): c, v = "", s
    BY_CONS[c].append((v, ni, gi))


def letter_tags(cv):
    if not cv: return []
    c, v = cv
    if c == "ch": c = "ch"            # छ
    key = c + v if c else v
    alias = {"cha": "cha", "chi": "cha", "chu": "cha", "che": "cha", "cho": "cha"}  # छ: Ārdrā (cha)
    if c == "ch":
        ni, gi = SYL["cha"]
        return ["nl:%d" % ni, "rl:%d" % (gi // 9)]
    if c == "j" and v in ("u", "e", "o"):
        return ["nl:abhijit", "rl:9"]
    if key in SYL:
        ni, gi = SYL[key]
        return ["nl:%d" % ni, "rl:%d" % (gi // 9), "ns:" + key]
    opts = BY_CONS.get(c)
    if not opts:
        alt = {"kh": "kh", "f": "ph", "z": "j", "q": "k", "w": "v", "x": "k", "ṅ": "ṅ", "ñ": "ñ", "l": "l"}.get(c)
        opts = BY_CONS.get(alt or "")
    if not opts: return []
    vi = VORD.index(v)
    best = min(opts, key=lambda o: (abs(VORD.index(o[0]) - vi), VORD.index(o[0])))
    return ["nl:%d" % best[1], "rl:%d" % (best[2] // 9)]


def first_syllable_eng(s):
    w = s.lower()
    w = re.sub(r"[^a-z]", "", w)
    if not w: return None
    m = re.match(r"(sh|ch|th|ph|kh|gh|bh|dh|jh|[bcdfghjklmnpqrstvwxyz]+)?(ee|ea|ie|oo|ou|ai|ay|ei|au|aw|ow|[aeiouy])?", w)
    c, v = m.group(1) or "", m.group(2) or ""
    if not v: return None
    # Ayaan, Ayesha, Aiyana: a + y before a vowel is the vowel a, not ai
    if v in ("ay", "ai") and re.match(r"[aeiou]", w[m.end():m.end() + 1] or "x"): v = "a"
    if v == "ai" and w[m.end():m.end() + 1] == "y": v = "a"
    c1 = {"sh": "s", "ch": "c", "th": "t", "ph": "ph", "kh": "kh", "gh": "g", "bh": "bh", "dh": "dh", "jh": "jh"}.get(c)
    if c1 is None:
        c1 = c[:1]
        if c1 == "c": c1 = "k" if v[:1] in ("a", "o", "u") else "s"
        c1 = {"f": "ph", "z": "j", "q": "k", "w": "v", "x": "s", "y": "y"}.get(c1, c1)
        if len(c) > 1 and c[:2] in ("tr", "dr", "pr", "br", "kr", "gr", "fr", "cr"): pass
    vm = {"ee": "i", "ea": "i", "ie": "i", "oo": "u", "ou": "u", "ai": "e", "ay": "e", "ei": "e", "au": "o", "aw": "o",
          "ow": "o", "y": "i"}
    return (c1, vm.get(v, v))


def syllables(iast):
    return len(re.findall(r"ai|au|[aāiīuūṛṝḷeo]", NFC(iast.lower())))


def syllables_eng(s):
    return max(1, len(re.findall(r"[aeiouy]+", s.lower().rstrip("e") or s.lower())))


# ------------------------------------------------------------------ class and member tags
FIN_TAGS, FIN_CLASS, FIN_COND = {}, {}, {}
for cls, v in FINALS.items():
    tg = [canon(t) for t in v.get("tags", [])]
    for g in ("M", "F"):
        for f in v.get(g, []):
            FIN_CLASS.setdefault(f, []).append(cls)
            if v.get("when"):
                FIN_COND.setdefault(f, []).append((v["when"], {t for t in tg if t}))
            else:
                FIN_TAGS.setdefault(f, set()).update(t for t in tg if t)


def fin_tags(p, first):
    """tags of a final member; the conditional classes (husband of a goddess, slayer of a demon,
    holding a weapon) only when the first member fits"""
    t = set(FIN_TAGS.get(p, set()))
    for when, tg in FIN_COND.get(p, []):
        if when == "female-first" and first[-1:] in ("A", "I", "U") and first not in ("mahA",):
            t |= tg
        elif when == "being-first" and (first in DEMONS or first in STEM_FIG):
            t |= tg
        elif when == "object-first" and first in HELD:
            t |= tg
    return t
CON_TAGS = {}
for cname, (words, tags) in CONCEPTS.items():
    tg = {canon(t) for t in tags} - {None}
    for w in words:
        CON_TAGS.setdefault(w, set()).update(tg)
# finals that need care: "dAsa" is 'fiend' in its first sense, the class gives the right meaning
NEG_PRE = {"a", "an", "nir", "nis", "niz", "nih", "nI"}
PREFIX = {"su", "dur", "dus", "vi", "sam", "saM", "pra", "anu", "aBi", "upa", "ati", "aDi", "ni", "parA", "pari", "A", "ut",
          "ud", "ava", "api", "prati", "sa", "sad", "sat", "mahA", "mahat", "ati"}


CLASS_GLOSS = {"lord": "lord", "husband": "lord, husband", "wife": "beloved, wife", "dear": "dear, beloved",
               "son": "son, child", "born": "born of", "slayer": "slayer, vanquisher", "remover": "remover, destroyer",
               "holder": "bearer, holder", "handed": "holding (in the hand)", "eyed": "eye", "faced": "face",
               "giver": "giver, bestower", "banner": "banner, emblem", "abode": "abode, dwelling", "dweller": "dwelling in",
               "devotee": "servant, devotee", "given": "given by, gift of", "worshipped": "worshipped",
               "praised": "praised", "form": "form, embodiment", "best": "best, foremost", "lustre": "lustre, light",
               "crest": "crest, crown", "clothed": "garment", "armed": "arm", "body": "body", "neck": "neck, throat"}
CON_GLOSS = {w: c for c, (ws, _) in CONCEPTS.items() for w in ws}
PREFIX_GLOSS = {"a": "not", "an": "not", "nir": "without", "nis": "without", "niz": "without", "su": "good, well",
                "dur": "hard, bad", "mahA": "great", "mahat": "great", "sarva": "all", "sa": "with", "saha": "with",
                "vi": "apart", "sam": "together", "pra": "forth", "ati": "beyond", "aDi": "over", "anu": "after",
                "aBi": "towards", "upa": "near", "prati": "towards", "ut": "up", "ud": "up", "ava": "down",
                "eka": "one", "dvi": "two", "tri": "three", "catur": "four", "paYca": "five", "zaz": "six",
                "sapta": "seven", "azwa": "eight", "nava": "nine, new", "daSa": "ten", "Sata": "hundred", "sahasra": "thousand"}


def member_gloss(p, last):
    """a short English gloss of a compound member, as used in names"""
    if p in PREFIX_GLOSS: return PREFIX_GLOSS[p]
    if last and p in FIN_CLASS: return CLASS_GLOSS.get(FIN_CLASS[p][0], "")
    if p in CON_GLOSS: return CON_GLOSS[p]
    if p in STEM_FIG: return "Name of " + " / ".join(sorted(FIGS[f]["l"] for f in STEM_FIG[p]))
    ss = senses_of(p, "M")
    pos = [s for s in ss[:6] if not s[4] and any(TAGS[k]["g"] in POSITIVE for k in s[1])]
    s = pos[0] if pos else next((s for s in ss if not s[4]), None)
    return short(s[0], 40) if s else ""


def member_tags(p, gender, last, first=""):
    if p in CON_TAGS: return set(CON_TAGS[p]), set()
    if last and (p in FIN_TAGS or p in FIN_COND): return fin_tags(p, first), set()
    if p in STEM_FIG: return set(), set(STEM_FIG[p])
    if len(p) <= 2 or p in PREFIX: return set(), set()
    sel = best_senses(p, gender, 1)
    return {t for t in sense_tags(sel) if TAGS[t]["g"] in POSITIVE and TAGS[t]["g"] != "nature"}, set()


# ------------------------------------------------------------------ Amarakośa synsets
VARGA_GROUP = {"1.1": "divine", "1.2": "light", "1.3": "nature", "1.4": "light", "1.5": "wisdom", "1.6": "wisdom",
               "1.7": "sound", "1.8": "animals", "1.9": "fierce", "1.10": "water", "2.1": "earth", "2.2": "earth",
               "2.3": "earth", "2.4": "plants", "2.5": "animals", "2.6": "body", "2.7": "ritual", "2.8": "power",
               "2.9": "wealth", "2.10": "role", "3.1": "virtue", "3.2": "virtue"}
SYN_OF = {}      # word -> synset id (only words in one synset)
SYNSETS = {}


def load_synsets():
    S = amara.load()
    cnt = collections.Counter(w for s in S for w, _ in s["words"])
    for s in S:
        if s["varga"] not in VARGA_GROUP or len(s["words"]) < 2 or len(s["artha_slp"]) < 3: continue
        SYNSETS[s["id"]] = s
        for w, _ in s["words"]:
            if cnt[w] == 1: SYN_OF[w] = s["id"]


def _words(g):
    return {w for w in re.findall(r"[a-z]{4,}", g.lower())} - {"with", "from", "that", "this", "which", "kind", "also", "being"}


def syn_agrees(p, sid):
    a = best_senses(p, "M", 1)
    if not a: return False
    s = SYNSETS[sid]
    others = [w for w, _ in s["words"] if w != p]
    gl = set()
    for w in others[:5]:
        b = best_senses(w, "M", 1)
        if b: gl |= _words(short(b[0][0], 80))
    return bool(_words(short(a[0][0], 80)) & gl)


def synset_tag(sid, used):
    s = SYNSETS[sid]
    tid = "am:%d" % sid
    if tid in TAGS: return tid
    words = [w for w, _ in s["words"]]
    # label: the Amarakośa's own topic word (artha), with its English sense, then the synonyms
    art = s["artha_slp"]
    sel = best_senses(art, "M", 1) if art in MW else []
    if not sel:
        for w in words[:3]:
            sel = best_senses(w, "M", 1)
            if sel: break
    words = sorted(words, key=lambda w: -used.get(w, 0))
    gl = short(sel[0][0], 36) if sel else ""
    head = NFC(slp_iast(art))
    head = head[:1].upper() + head[1:]
    lab = head + (" (" + gl + ")" if gl else "") + ": " + ", ".join(NFC(slp_iast(w)) for w in words[:4]) + ("…" if len(words) > 4 else "")
    addtag(tid, lab, VARGA_GROUP[s["varga"]])
    TAGS[tid]["syn"] = True
    return tid


# ------------------------------------------------------------------ meaning words
ENGLISH_OK = {"lord", "gold", "moon", "sun", "light", "fire", "water", "king", "star", "love", "dear", "son", "lotus",
              "glory", "hero", "brave", "pure", "bright", "joy", "mind", "heart", "hand", "eye", "face", "body", "form",
              "word", "best", "good", "great", "wind", "sky", "earth", "rain", "cloud", "tree", "flower"}
STOP =set("""uncertain traditionally tradition linked origin proposed popularly perhaps form forms unknown surname family roman katharo katharos magi three probably meaning the and of a an or to in with by for from as on at his her its one who which that this having being name names
male female given also very much other any kind sort used use said like made make into upon whose what when where there
their them they than then such some many more most less least been were was are is be not no nor but if so too same own
each every all both either neither may might can could shall should will would must about after before over under between
among through during without within along across against towards toward around because while although though since until
unless whether something anything everything nothing someone anyone everyone person people thing things particular partic
certain various several kinds manner way ways part parts place state condition quality act action esp ifc comp accord comm
gram lit fig sch ved mostly often usually chiefly especially probably perhaps opp another anything etc only even well just
having possessing possessed full containing consisting causing making doing being going become becoming called named
belonging relating related produced proceeding coming connected regard referring applied applicable epithet surname
given word words term meaning means sense also form forms variant spelling short modern arabic hebrew persian latin greek
english punjabi hindi sanskrit language languages literally literal translation equivalent derived diminutive feminine
masculine unisex short-form nickname pet-form version name-day saint common popular usage used
down together forth away near apart below above beyond back quite still itself whence wherefore everywhere actually
easily faintly firmly fully richly later earlier former last past give bring carry come does goes reach look found taken
held borne done gone known heard liked caught brought getting gaining taking keeping bringing laying placing placed setting
standing lying imply occur want matter object purpose occasion reference result effect cause number line point side class
piece portion division half base member entity general actual proper similar resembling opposite alway prob specy interj
interrog onomat patr pron writ weapo anythin metron aspirate guttural palatal dental cerebral labial vowel consonant noun
prefix prefixed suffix interjection exclamation sentence letter syllable verb root accent case plural singular dual
compound particle indecl gender neuter adverb adjective participle denominative causal desiderative intensive
mentioned stated described explained occurring occurs belongs belong according chap verse quoted cited called""".split())

# meaning words put under a concept by hand (the regexes of tagdata.py don't reach them)
KW_PARENT = {"bestower": "generosity", "bestowing": "generosity", "bestowed": "generosity", "granting": "generosity",
             "conferring": "generosity", "remover": "remover-of-ills", "removing": "remover-of-ills",
             "power": "strength", "great": "excellence", "good": "dharma", "knowing": "wisdom", "knower": "wisdom",
             "pleasant": "joy", "pleasing": "joy", "agreeable": "joy", "pleased": "joy", "enjoyment": "joy",
             "sprightly": "joy", "jocund": "joy", "welfare": "auspicious", "luck": "auspicious", "success": "victory",
             "safety": "protector", "defence": "protector", "bulwark": "protector", "supporter": "preserver",
             "supporting": "preserver", "spiritual": "holy", "consecrated": "holy", "religious": "holy",
             "prayer": "worship", "reverence": "worship", "eulogy": "worship", "hymn": "worship", "praising": "worship",
             "free": "liberation", "release": "liberation", "monk": "yoga", "mendicant": "yoga", "merit": "dharma",
             "precept": "dharma", "ordinance": "dharma", "loveliness": "beauty", "elegance": "beauty",
             "beneficent": "compassion", "genuine": "truth", "lofty": "excellence", "distinguished": "excellence",
             "prominent": "excellence", "surpassing": "excellence", "extraordinary": "excellence", "crystal": "jewel",
             "thriving": "wealth", "property": "wealth", "money": "wealth", "majesty": "king", "throne": "king",
             "princely": "king", "dominion": "king", "rule": "king", "ruling": "king", "regent": "king",
             "delicious": "sweetness", "divinity": "divine", "pious": "devotion", "manliness": "courage",
             "ancient": "first", "vigorous": "strength", "supernatural": "mystery", "incorporeal": "unknowable",
             "accomplished": "art", "accomplishment": "art", "ability": "art", "orator": "speech", "teaching": "teacher",
             "pupil": "teacher", "disciple": "teacher", "physician": "health", "curing": "health", "planet": "stars",
             "garuda": "eagle", "summit": "mountain", "ridge": "mountain", "lasting": "immortal", "perpetual": "immortal",
             "continual": "immortal", "essence": "self", "existence": "self", "seed": "fertility", "growth": "fertility",
             "increase": "abundance", "abounding": "abundance", "numerous": "abundance", "thousand": "infinite",
             "blue": "dark-complexion", "yellow": "gold", "reddish": "beauty", "variegated": "beauty", "dappled": "beauty",
             "firmness": "steadfast", "stationary": "steadfast", "established": "steadfast", "effort": "discipline",
             "shrewd": "intelligence", "clear": "purity", "cleansed": "purity", "warmth": "fire", "flaming": "fire",
             "milk": "nourishment" if False else "fertility", "rice": "fertility", "wrestler": "warrior",
             "boxer": "warrior", "army": "warrior", "troop": "warrior", "missile": "weapon", "bolt": "weapon",
             "dart": "weapon", "scimitar": "weapon", "club": "weapon", "staff": "weapon", "fortress": "protector",
             "castle": "protector", "mansion": "home", "seat": "home", "abiding": "home", "station": "home",
             "ford": "pilgrimage", "road": "world", "path": "world", "flood": "water", "current": "river",
             "flow": "river", "shell": "conch", "feather": "peacock", "tusk": "elephant", "mare": "horse",
             "herdsman": "cow", "cowherd": "cow", "aloe": "fragrance", "resin": "fragrance", "smell": "fragrance",
             "wood-apple": "fruit", "jujube": "fruit", "herb": "plants" if False else "leaves", "plant": "leaves",
             "kettledrum": "music", "chanted": "music", "sung": "music", "tone": "music", "chaplet": "garland",
             "apparel": "garment", "family": "lineage", "race": "lineage", "tribe": "lineage", "birth": "born-of",
             "born": "born-of", "womb": "mother", "woman": "wife" if False else "mother", "sister": "friend"}
NEGATIVE = set("""evil wicked vicious cruel dangerous dead pain disease trouble unhappiness fear dread danger enemy hostile harsh
rough wretched notorious disorder perishing injure killing hunting attack uproar tumult alarm crying uneasy uncomfortable
unpleasant disagreeable inferior mercenary slave arrogance pride abandoned fetter wrong unfit hindrance dangerou sting
fang biting cheating rogue wine servile distracted devouring circumvention cutting splitting breaking falling sleeping
disappear broken burnt death fiend demon ghost sinful sin vile base low mean poor misery poverty sorrow grief weeping
anger angry rage fierce terrible frightful horrible dreadful ugly deformed crooked lame blind deaf mad insane drunk
drunken thief robber liar deceit deceitful fraud enmity hatred jealous jealousy envy greed greedy lust lustful
quarrel quarrelsome strife war battle slaughter blood bloody corpse cremation impure dirty foul stench stinking rotten
barren childless widow outcast semen sexual corrupted spoilt fatigue agitation trembling devoid scanty""".split())


def keywords(text):
    out = set()
    # member glosses ("rāma ‘pleasing’ + dāsa ‘servant’"): only the English inside the quotes
    if "‘" in text and " + " in text:
        text = " ".join(re.findall(r"‘([^’]*)’", text))
    for w in re.split(r"[\s,;:.()\[\]‘’'\"!?/=&]+", text):
        if not re.fullmatch(r"[A-Za-z]+(?:-[A-Za-z]+)*", w): continue      # IAST words and fragments
        if w.lower() in MW and w.lower() not in ENGLISH_OK: continue      # a Sanskrit word in the gloss
        if w[:1].isupper() and w.lower() not in ("god", "lord"): continue
        w = w.lower()
        if len(w) < 4 or w in STOP: continue
        if w.endswith("ies") and len(w) > 5: w = w[:-3] + "y"
        elif w.endswith("es") and re.search(r"(ss|sh|ch|x)es$", w): w = w[:-2]
        elif w.endswith("s") and not w.endswith(("ss", "us", "is", "ous")) and len(w) > 4: w = w[:-1]
        if w in STOP or len(w) < 4: continue
        out.add(w)
    return out


# ------------------------------------------------------------------ main
LIT_EPIC = re.compile(r"^(MBh|R|Rām|Hariv)\b")
LIT_VEDIC = re.compile(r"^(RV|AV|VS|TS|ŚBr|TBr|AitBr|ChUp|BṛĀrUp|Up|KaṭhUp|MaitrS|KāṭhS|Kauś|ŚāṅkhŚr|ĀśvŚr|Nir|Br)\b")
LIT_PUR = re.compile(r"^(Pur|BhP|VP|MārkP|VāyuP|Skandap|PadmaP|MatsyaP|KūrmaP|LiṅgaP|BrahmaP|AgP|GarP|BrahmavP|KālP|DevīP|BrahmāṇḍaP|Hariv|ŚivaP|NārP)\b")


ISL_LANG = {"Arabic", "Persian", "Urdu", "Turkish", "Hindustani"}
SEM = {"hebrew", "aramaic", "syriac", "biblical"}
WEST = {"germanic", "celtic", "european", "latin", "greek", "english", "coptic"}
ISL = {"arabic", "persian", "turkish", "urdu"}
IND = {"sanskrit", "hindi", "punjabi", "tamil", "telugu", "kannada", "malayalam", "bengali", "marathi", "gujarati",
       "odia", "nepali", "assamese", "pali"}


def world_meanings(W):
    """Fill the meaning and the language of origin of world names: the curated list first (world_curated.py),
    then the name's own meaning, then the Wiktionary etymologies (world_meanings.py). A meaning that is only
    another name ('Sarah', 'Alexander') becomes 'form of Alexander, defender of people' when that name's
    meaning is known, else it is dropped."""
    from world_curated import M as CUR
    WM = json.load(open(os.path.join(ROOT, "work", "world_meanings.json"), encoding="utf-8"))
    names = {e["name"].lower() for e in W} | set(CUR) | set(WM)

    def known(n):
        n = n.lower()
        if n in CUR: return CUR[n][0]
        return (WM.get(n) or {}).get("m") or ""

    def clean(m):
        m = (m or "").strip().strip(".;, ")
        if not m: return ""
        if re.fullmatch(r"[A-Z][a-zé]+(?:\s+[A-Z][a-z]+)?", m) and m.lower() in names:
            k = known(m)
            return ("form of " + m + ", " + k) if k and k.lower() != m.lower() and not re.fullmatch(r"[A-Z][a-z]+", k) else ""
        return m

    n_cur = n_wm = n_eas = 0
    EAS = json.load(open(os.path.join(ROOT, "work", "easton_meanings.json"), encoding="utf-8"))
    for e in W:
        k = e["name"].lower()
        if k in CUR and not (CUR[k][1] in WEST and e.get("lang") in ("Persian", "Old Persian", "Avestan", "Arabic", "Urdu")
                             and not any(x.startswith(("Bible", "Wiktionary (English)")) for x in e["src"])):
            e["m"], e["origin"] = CUR[k][0], CUR[k][1]
            n_cur += 1
            continue
        if e.get("lang") == "modern":
            continue
        m = clean(e.get("m"))
        r = WM.get(k) or {}
        if not m:
            m = clean(r.get("m"))
            if m: n_wm += 1
        if not m and any(x.startswith("Bible") for x in e["src"]) and k in EAS:
            m = EAS[k] + " (Easton)"
            n_eas += 1
        e["m"] = m
        if r.get("origin"): e["origin"] = r["origin"]
    print("world meanings: curated", n_cur, "; from etymologies", n_wm, "; from Easton", n_eas, "; with a meaning",
          sum(1 for e in W if e.get("m")), "of", len(W))


def world_communities(e, o, ffaith):
    """Which communities use a world name. From the language of origin and the language of the name's form
    (Yusuf is the Arabic form, Joseph the English one), not from every dictionary that lists it."""
    src = e["src"]
    wl = {s[12:-1] for s in src if s.startswith("Wiktionary (")}
    lang = e.get("lang") or ""
    bible = any(s.startswith("Bible") for s in src)
    isl_form = (lang in ISL_LANG or any(s.startswith("99 Names") for s in src) or ffaith == {"muslim"}
                or re.match(r"(Arabic|Turkish|Persian|Urdu) form", e.get("m") or "") is not None)
    isl_any = isl_form or "muslim" in ffaith or bool(wl & {"Arabic", "Persian", "Urdu"})
    eng = "English" in wl
    sikh = any(s.startswith("Sikh name") for s in src)
    c = set()
    if o in ISL:
        if isl_any: c.add("muslim")
        else: c |= {"christian", "western"}           # Jasmine, Jasper: Western names of Persian origin
        if "parsi" in ffaith: c.add("parsi")
    elif o == "avestan":
        c.add("parsi")
        if isl_any: c.add("muslim")
        if bible or (eng and not isl_form): c |= {"christian", "western"}
    elif o in SEM:
        if isl_form: c.add("muslim")
        if not isl_form:
            if bible or eng or not c: c.add("christian")
            if (bible or "Hebrew" in wl or lang in ("Hebrew", "Yiddish")) and lang not in ISL_LANG: c.add("jewish")
        if "jewish" in ffaith: c.add("jewish")
        if "christian" in ffaith: c.add("christian")
    elif o in WEST:
        c |= {"christian", "western"}
        if lang in ISL_LANG and "muslim" in ffaith: c.add("muslim")
    elif o == "punjabi":
        c.add("sikh")
        if "hindu" in e["comm"]: c.add("hindu")
    elif o in IND:
        c.add("hindu")
        if lang == "Punjabi" and "Punjabi" in wl: c.add("sikh")
    elif o == "yiddish":
        c.add("jewish")
    else:
        c |= set(e["comm"])
    if sikh or "sikh" in ffaith: c.add("sikh")
    if any(s.startswith("Popular modern") for s in src):
        c |= set(e["comm"]) | {"hindu"}
        if re.search(r"\b(Arabic|Persian|Urdu|Muslim)", e.get("m") or ""): c.add("muslim")
    if not c and not any(s.startswith("Wikidata") for s in src): c = {"western"}
    return sorted(c)


def main():
    global MW
    MW = mw_load()
    load_synsets()
    I = json.load(open(os.path.join(ROOT, "work", "inventory.json"), encoding="utf-8"))
    L, W = I["indic"], I["world"]
    EX = json.load(open(os.path.join(ROOT, "work", "expansions.json"), encoding="utf-8"))["forms"]
    pe_keys = set(re.findall(r"<k1>([^<]+)<k2>", open(os.path.join(ROOT, "sources", "cologne", "pe.txt"), encoding="utf-8").read()))
    bible = {p["fields"].get("slug"): p["fields"] for p in json.load(open(os.path.join(ROOT, "sources", "bible", "people.json"), encoding="utf-8"))}

    # figures for MW references and deity values (references found 3+ times become figure tags)
    refc = collections.Counter(r for x in L for r in x["refs"])
    for r, n in refc.items():
        if n >= 2: fig_of(r, make=True)
    for x in L:
        for d in x["deity"]: fig_of(d, make=True)
    member_use = collections.Counter(p for x in L for p in (x["parts"] or []))

    out_l = []
    for x in L:
        stem, g = x["s"], x["g"]
        t, fd, fa, why = set(), set(), set(), {}
        roles = set()
        # meaning
        if "modern" in x["cat"] and x.get("modern", {}).get("note") and not MW.get(stem):
            sel = []
        else:
            sel = best_senses(stem, g, 2)
        if STEM_FIG.get(stem):
            # a name of a deity or hero: its dictionary word senses are often side meanings (gaṇeśa 'a class
            # of Siddhas', durgā 'the Indigo plant'); keep only senses that say something good about the name
            sel = [s for s in senses_of(stem, g)[:6] if not s[4] and any(TAGS[k]["g"] in POSITIVE for k in s[1])][:2]
            who = sorted({FIGS[f]["l"] for f in STEM_FIG[stem]})
            meaning = "Name of " + " / ".join(who) + ("; " + "; ".join(short(s[0]) for s in sel) if sel else "")
        else:
            meaning = "; ".join(short(s[0]) for s in sel)
        t |= sense_tags(sel)
        parts = x["parts"] or [stem]
        if len(parts) > 1 and sel:
            # a dictionary word with its own senses: its members only add linked figures
            for p in parts:
                fa |= STEM_FIG.get(p, set())
        elif len(parts) > 1:
            neg = parts[0] in NEG_PRE
            mem_gl = []
            for j, p in enumerate(parts):
                if not sel and len(p) > 1:
                    gl = member_gloss(p, j == len(parts) - 1)
                    mem_gl.append(NFC(slp_iast(p)) + (" ‘" + gl + "’" if gl else ""))
                if neg and j == 1: continue
                mt, mf = member_tags(p, g, j == len(parts) - 1, parts[-2] if len(parts) > 1 else "")
                t |= mt; fa |= mf
                if p in SYN_OF and syn_agrees(p, SYN_OF[p]): t.add(synset_tag(SYN_OF[p], member_use))
            for cls in FIN_CLASS.get(parts[-1], []):
                pass
            if not meaning and mem_gl:
                meaning = " + ".join(mem_gl)
        if stem in CON_TAGS: t |= CON_TAGS[stem]
        if stem in SYN_OF and syn_agrees(stem, SYN_OF[stem]): t.add(synset_tag(SYN_OF[stem], member_use))
        if not meaning:
            m0 = x["m"] or ""
            if m0 and not m0.startswith("[") and not re.match(r"(?:\(\S+\),?\s*)?(?:[mf]\.\s*)?(?:N\.\s*)?of\b", m0):
                meaning = short(clean_sense(m0), 90)
                t |= {k for k in gloss_tags(meaning) if k not in FIERCE}
        if "modern" in x["cat"] and x.get("modern", {}).get("note"):
            meaning = x["modern"]["note"]
        # figures
        d1, l1, r1 = names_info(x["names"])
        roles |= r1
        deit = {d for d in (fig_of(d, make=True) for d in x["deity"]) if d}
        # direct (the name designates the figure, so it carries the figure's story):
        #   a curated name of the figure (figures.py stems, curation.DEITY), or
        #   a name with no ordinary meaning of its own that MW gives as an epithet of the figure,
        #   or that only the sahasranāmas / aṣṭottaras of one or two deities use
        if STEM_FIG.get(stem):
            fd |= STEM_FIG[stem]
            fa |= d1 | l1 | deit
        elif not sel:
            fd |= d1
            if len(deit) <= 2 and ("list-name" in x["cat"] or "epithet" in x["cat"]) and not d1:
                fd |= deit
            else:
                fa |= deit
            fa |= l1
        else:
            fa |= d1 | l1 | deit
        for r in x["refs"]:
            f = fig_of(r)
            if f and f not in fd: fa.add(f)
        if stem in DEMONS: roles.add("demon")
        for f in fd:
            if FIGS[f]["kind"] == "demon": roles.add("demon")
        # a demon role only counts when the name has no ordinary meaning (Kamala is also 'N. of an Asura')
        if "demon" in roles and sel and stem not in DEMONS:
            roles.discard("demon")
        fa -= fd
        # astro
        for k, (lab, words) in ASTRO.items():
            if stem in words: t.add(k)
        if stem in NAKSHATRA: t.add("nk:%d" % NAKSHATRA.index(stem))
        for i, (w, lab) in enumerate(MONTHS):
            if stem == w: t.add("mo:%d" % i)
        t |= set(letter_tags(first_syllable_iast(x["f"])))
        # faith / origin / usage
        t.add("c:" + x["faith"])
        if "sikh" in x.get("comm", []): t.add("c:sikh")
        t.add("o:sanskrit")
        u = x["usage"]
        if u["used"]: t.add("u:used-abroad")
        if u["M"] + u["F"] >= 100: t.add("u:popular-abroad")
        tot = u["M"] + u["F"]
        if tot >= 20 and min(u["M"], u["F"]) >= 0.15 * tot: t.add("u:unisex")
        mo = x.get("modern")
        if mo and mo.get("popular"): t.add("u:popular-modern")
        if mo and (mo.get("wd") or any("Wiktionary" in s for s in mo["src"])): t.add("u:used-in-india")
        if "list-name" in x["cat"]: t.add("u:sacred-list")
        if x["src"].get("L", {}).get("lists", 0) >= 5: t.add("u:many-lists")
        lit = x["lit"] + [l for s in MW.get(stem, [])[:12] for l in s["lit"]]
        if any(LIT_EPIC.match(l) for l in lit): t.add("u:epic")
        if any(LIT_VEDIC.match(l) for l in lit): t.add("u:vedic")
        if any(LIT_PUR.match(l) for l in lit) or (stem in pe_keys and set(x["cat"]) & {"person", "being", "epithet"}): t.add("u:puranic")
        if t & {"u:epic", "u:vedic", "u:puranic"}: t.add("u:classical")
        if not (t & {"u:sacred-list", "u:used-abroad", "u:used-in-india", "u:popular-modern"}): t.add("u:rare")
        n = syllables(x["f"])
        if n <= 2: t.add("u:short-name")
        if n >= 5: t.add("u:long-name")
        for r in roles: t.add("r:" + r)
        t = {k for k in t if k in TAGS}
        names_txt = "; ".join(re.sub(r"^(?:(?:m|f|n)\.\s*)+", "", NFC(n)).strip() for n in x["names"][:4])
        out_l.append({"t": sorted(t), "fd": sorted(fd), "fa": sorted(fa), "m": meaning[:160], "who": names_txt[:160]})

    # meaning words: every word of the dictionary meanings used by 4+ names becomes a tag under its concept
    # (Light > radiant, effulgent, splendour ...), so a person can pick an exact quality
    kw_l = [keywords(re.sub(r"^Name of [^;]*;?\s*", "", o["m"])) if not o["m"].startswith(("Modern", "Hindi", "Persian", "Arabic", "Irish", "Western", "Greek", "Variant", "Spelling", "Short form", "Sanskrit ārava")) else set() for o in out_l]
    world_meanings(W)
    kw_w = [keywords(world_tag_text(e.get("m"))) if e.get("lang") != "modern" else set() for e in W]
    kc = collections.Counter(k for s in kw_l + kw_w for k in s)
    addtag("unpleasant", "Unpleasant or negative meaning", "fierce")
    for k, n in kc.items():
        if n < 4 or k in TAGS or k + "s" in TAGS: continue
        if k in NEGATIVE: par = "unpleasant"
        elif k in KW_PARENT and KW_PARENT[k] in TAGS: par = KW_PARENT[k]
        else: par = next((cid for cid, rx in CONCEPT_RE if rx.search(k)), None)
        if par is None and n < 8: continue
        addtag("w:" + k, k[:1].upper() + k[1:], TAGS[par]["g"] if par else "words", par)
    GROUPS["words"] = "Other meaning words"
    for o, s in zip(out_l, kw_l):
        o["t"] = sorted(set(o["t"]) | {"w:" + k for k in s if "w:" + k in TAGS})

    # expansions: inherit, recompute letters / length / attestation
    out_e = []
    for src, slp, g, ev, rule in EX:
        x, o = L[src], out_l[src]
        f = NFC(slp_iast(slp))
        t = {k for k in o["t"] if not k.startswith(("nl:", "rl:", "u:", "nk:", "mo:"))}
        t |= {"c:" + x["faith"], "o:sanskrit"}
        t |= set(letter_tags(first_syllable_iast(f)))
        t.add("u:dictionary-form" if ev in ("B", "C") else "u:unattested" if ev == "D" else "u:sacred-list")
        if ev in ("B", "C"): t.add("u:classical" if ev == "C" else "u:rare")
        n = syllables(f)
        if n <= 2: t.add("u:short-name")
        if n >= 5: t.add("u:long-name")
        keep_fig = bool(set(x["cat"]) & {"list-name", "epithet"})
        out_e.append({"t": sorted(t), "fd": o["fd"] if keep_fig else [], "fa": o["fa"] if keep_fig else []})

    # world names
    ORIG = {"Arabic": "arabic", "Hebrew": "hebrew", "Biblical": "biblical", "Latin": "latin", "Ancient Greek": "greek",
            "Greek": "greek", "Koine Greek": "greek", "Persian": "persian", "Old Persian": "avestan", "Avestan": "avestan",
            "Punjabi": "punjabi", "Hindi": "hindi", "Hindustani": "hindi", "Urdu": "urdu", "Turkish": "turkish",
            "Aramaic": "aramaic", "Syriac": "syriac", "Classical Syriac": "syriac", "Yiddish": "yiddish",
            "Coptic": "coptic", "English": "english", "Old English": "english", "Portuguese": "european",
            "Russian": "european", "Armenian": "european", "Malayalam": "malayalam", "Tamil": "tamil", "Old Tamil": "tamil",
            "Telugu": "telugu", "Gujarati": "gujarati", "Bengali": "bengali", "Marathi": "marathi", "Kannada": "kannada",
            "Sanskrit": "sanskrit", "modern": "modern", "Pali": "pali", "Prakrit": "hindi", "Nepali": "nepali"}
    WFIG = collections.defaultdict(set)
    for key, f in F.items():
        if f["faith"] in ("muslim", "christian", "jewish", "parsi", "sikh"):
            for k in f["keys"]:
                WFIG[k.lower()].add("f:" + key)
    out_w = []
    for e in W:
        t, fd, fa, roles = set(), set(), set(), set()
        lang = e.get("lang", "")
        m = e.get("m", "") or ""
        if lang != "modern" and m:
            t |= gloss_tags(world_tag_text(m))
            if re.search(r"\bservant\b", m, re.I) and re.search(r"\b(god|lord|merciful|the)\b", m, re.I):
                t.add("servant-of-god")
        if any(s.startswith("99 Names") for s in e["src"]):
            if not e["name"].lower().startswith(("abd", "abdul", "abdur", "abdus")): roles.add("99-names-attr")
            t.add("99-names")
        for s in [e["name"]] + e["sp"]:
            fd |= WFIG.get(s.lower(), set())
        fg = e.get("fig") or ""
        cur_fd = set(fd)
        if fg.startswith("bible:"):
            p = bible.get(fg[6:])
            if p:
                if not fd:
                    tid = "b:" + p.get("name", e["name"])
                    if tid not in TAGS:
                        addtag(tid, "Bible: " + p.get("name", e["name"]), "figure")
                        FIGS[tid] = {"l": "Bible: " + p.get("name", e["name"]), "story": [], "traits": [], "faith": "christian",
                                     "kind": "biblical", "auto": True}
                    fd.add(tid)
                txt = (p.get("dictionaryText") or "")[:300].lower() if not cur_fd else ""
                if re.search(r"\bking of\b|\bthe king\b", txt): roles.add("king")
                if re.search(r"\bqueen\b", txt): roles.add("queen")
                if re.search(r"\bprophet", txt): roles.add("prophet")
                if re.search(r"\bpriest", txt): roles.add("priest")
                if re.search(r"\bjudge\b", txt): roles.add("judge")
                if re.search(r"\bapostle|\bdisciple", txt): roles.add("apostle")
        for f in fd:
            if F.get(f[2:], {}).get("kind") == "prophet": roles.add("prophet")
            if F.get(f[2:], {}).get("kind") == "guru": roles.add("guru")
        o = e.get("origin") or ORIG.get(lang)
        comm = world_communities(e, o, {F[f[2:]]["faith"] for f in fd if f[2:] in F})
        e["comm2"] = comm
        for c in comm: t.add("c:" + c)
        if o: t.add("o:" + o)
        u = e["usage"]
        if u["used"]: t.add("u:used-abroad")
        if u["M"] + u["F"] >= 100: t.add("u:popular-abroad")
        tot = u["M"] + u["F"]
        if (tot >= 20 and min(u["M"], u["F"]) >= 0.15 * tot) or e["g"] == "U": t.add("u:unisex")
        if any(s.startswith("Bible") for s in e["src"]): t.add("u:biblical")
        if "muslim" in comm and (any(s.startswith("99 Names") for s in e["src"]) or any(F[f[2:]]["faith"] == "muslim" for f in fd if f[2:] in F)):
            t.add("u:quranic")
        if "sikh" in comm: t.add("u:sikh-scripture") if any(F[f[2:]]["faith"] == "sikh" for f in fd if f[2:] in F) else None
        if any(s.startswith("Popular modern") for s in e["src"]): t.add("u:popular-modern")
        if any("Wikidata" in s for s in e["src"]): t.add("u:used-in-india")
        sp0 = e["sp"][0] if e["sp"] else e["name"]
        t |= set(letter_tags(first_syllable_eng(sp0)))
        n = syllables_eng(sp0.split()[0])
        if n <= 2: t.add("u:short-name")
        if n >= 5: t.add("u:long-name")
        for r in roles: t.add("r:" + r)
        t = {k for k in t if k in TAGS}
        t |= {"w:" + k for k in kw_w[len(out_w)] if "w:" + k in TAGS}
        out_w.append({"t": sorted(t), "fd": sorted(fd), "fa": sorted(fa), "m": (e.get("m") or "")[:160], "o": o, "c": comm})

    # drop synset tags and automatic figure tags that only one name uses
    use = collections.Counter(k for o in out_l + out_e + out_w for k in o["t"] + o["fd"] + o["fa"])
    drop = {k for k, v in TAGS.items() if (v.get("syn") or FIGS.get(k, {}).get("auto")) and use[k] < 2}
    for o in out_l + out_e + out_w:
        o["t"] = [k for k in o["t"] if k not in drop]
        o["fd"] = [k for k in o["fd"] if k not in drop]
        o["fa"] = [k for k in o["fa"] if k not in drop]
    for k in drop:
        TAGS.pop(k, None); FIGS.pop(k, None)
    use = collections.Counter(k for o in out_l + out_e + out_w for k in o["t"] + o["fd"] + o["fa"])
    for o in out_l + out_e + out_w:
        for f in o["fd"]:
            use.update(FIGS[f]["story"]) if f in FIGS else None

    tags = [[k, v["l"], v["g"], v["p"], use.get(k, 0)] for k, v in TAGS.items()]
    figs = {k: {"l": v["l"], "story": v["story"], "faith": v["faith"], "kind": v["kind"]} for k, v in FIGS.items() if v["story"]}
    json.dump({"groups": GROUPS, "tags": tags, "figures": figs}, open(os.path.join(ROOT, "work", "tags.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"indic": out_l, "exp": out_e, "world": out_w}, open(os.path.join(ROOT, "work", "tagged.json"), "w", encoding="utf-8"), ensure_ascii=False)
    used = [t for t in tags if t[4] > 0]
    print(len(tags), "tags;", len(used), "used by at least one name")
    print("by group:", collections.Counter(t[2] for t in used).most_common())
    allo = out_l + out_e + out_w
    print("names:", len(allo), "; tags per name (mean):", round(sum(len(o["t"]) + len(o["fd"]) + len(o["fa"]) for o in allo) / len(allo), 1))
    print("Indic with a direct figure:", sum(1 for o in out_l if o["fd"]), "; with linked:", sum(1 for o in out_l if o["fa"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
