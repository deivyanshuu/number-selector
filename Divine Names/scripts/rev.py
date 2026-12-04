"""English spelling of an Indian name -> the Sanskrit word it comes from.

The spelling is read back into every Sanskrit (SLP1) string it could stand for (a = a/ā, sh = ś/ṣ,
t = t/ṭ, n = n/ṇ/ṅ/ñ/ṃ, ee = ī, x = kṣ, final consonant = word with the short a dropped as in
Hindi, ...). A candidate is accepted if it is a Monier-Williams/Apte headword (or a regular
feminine of one), or a two-member compound of headwords joined by the usual sandhi with a
known compound final (Rajesh = rāja + īśa). The forward spelling of the candidate must give back
the English spelling (spell.spellings), so a match is always a real spelling of the word.

find(eng) -> list of (slp1, how, score) best first
"""
import itertools, os, re, sys, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spell import spellings
from mwfull import load as mw_load, slp_iast
from segment import in_h, finals, left_forms, SUFFIXY
from expand import join2

# English letter groups -> SLP1 options (longest first)
G = [("aa", ["A"]), ("ee", ["I"]), ("oo", ["U"]), ("ou", ["O"]), ("ow", ["O"]), ("ai", ["E", "ai"]), ("au", ["O"]),
     ("ksh", ["kz"]), ("chh", ["C", "cC"]), ("ch", ["c", "C"]), ("sh", ["S", "z"]), ("kh", ["K"]), ("gh", ["G"]),
     ("jh", ["J"]), ("th", ["T", "t", "W"]), ("dh", ["D", "Q"]), ("ph", ["P"]), ("bh", ["B"]), ("gy", ["jY"]),
     ("gn", ["jY", "gn"]), ("jn", ["jY"]), ("ri", ["f", "ri", "rI"]), ("ru", ["f", "ru", "rU"]), ("x", ["kz"]),
     ("a", ["a", "A"]), ("i", ["i", "I"]), ("u", ["u", "U"]), ("e", ["e"]), ("o", ["o"]),
     ("k", ["k"]), ("g", ["g"]), ("c", ["k"]), ("j", ["j"]), ("t", ["t", "w"]), ("d", ["d", "q"]),
     ("n", ["n", "R", "M", "N", "Y"]), ("p", ["p"]), ("b", ["b", "v"]), ("m", ["m", "M"]), ("y", ["y"]), ("r", ["r"]),
     ("l", ["l"]), ("v", ["v"]), ("w", ["v"]), ("s", ["s", "S", "z"]), ("h", ["h", "H"]), ("f", ["P"]), ("z", ["j"]),
     ("q", ["k"])]
GK = sorted(G, key=lambda x: -len(x[0]))
VOW = set("aAiIuUfeEoO")
# words with a sad or unkind meaning: a compound reading through them is not offered (Mukesh is not "lord of the mute")
NEG = {"mUka", "muka", "dIna", "qIna", "raja", "rajas", "anDa", "baDira", "kfpaRa", "duHKa", "Soka", "roga", "pApa",
       "mfta", "preta", "Bita", "BIta", "dIna", "kzudra", "nIca", "hIna", "Kala", "dAsa", "Sava", "vyADi", "SUdra",
       "dAsI", "kAka", "SUkara", "Svan", "gardaBa", "uzwra", "mUQa", "jaqa", "paSu"}


def _tok(e):
    out, i = [], 0
    while i < len(e):
        for k, opts in GK:
            if e.startswith(k, i):
                out.append(opts); i += len(k); break
        else:
            return None
    return out


@functools.lru_cache(maxsize=None)
def candidates(eng, limit=20000):
    e = re.sub(r"[^a-z]", "", eng.lower())
    t = _tok(e)
    if not t: return ()
    n = 1
    for o in t: n *= len(o)
    if n > limit: return ()
    res = set()
    for combo in itertools.product(*t):
        s = "".join(combo)
        res.add(s)
        if s[-1] not in VOW: res.add(s + "a")           # Hindi short form: Rajesh = rAjeSa
        # inserted schwa (Navneet = navanIta, Jagdish = jagadISa)
    return tuple(res)


_MW = None


def mw():
    global _MW
    if _MW is None: _MW = mw_load()
    return _MW


_FREQ = None


def member_freq():
    """How often a word is a member of a known name (indic_lemmas parts) - Rajesh is raja+ISa? no: rAja+ISa."""
    global _FREQ
    if _FREQ is None:
        import json, collections
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "indic_lemmas.json")
        _FREQ = collections.Counter()
        for x in json.load(open(f, encoding="utf-8")):
            for p in (x["parts"] or []):
                _FREQ[p] += 1
            _FREQ[x["s"]] += 3
    return _FREQ


def _name_score(slp):
    import math
    ss = mw().get(slp, [])
    return (1 if any(s["name"] for s in ss) else 0) + (1.5 if any(not s["name"] for s in ss) else 0)         + math.log(1 + member_freq()[slp]) * 0.5


def find(eng, schwa=True, hindi=True):
    eng_l = re.sub(r"[^a-z]", "", eng.lower())
    out = {}
    cands = set(candidates(eng_l))
    if schwa:
        # Hindi drops a medial short a: try putting it back between two consonants (Jagdish, Navneet)
        e = eng_l
        for i in range(1, len(e) - 1):
            if e[i] not in "aeiou" and e[i + 1] not in "aeiouyhr" and e[i - 1] in "aeiou":
                cands |= set(candidates(e[:i + 1] + "a" + e[i + 1:]))
    # Hindi epenthesis read back: Karan -> karRa, Dharam -> Darma
    m = re.match(r"(.*[aeiou]r)a([nm])$", eng_l)
    if m: cands |= set(candidates(m.group(1) + m.group(2)))
    FN = finals()
    more = set()
    for c in cands:                       # an- and in-stems: Atharv(a) = atharvan, Swami = svAmin
        if c.endswith("a"): more.add(c + "n")
        if c.endswith("I"): more.add(c[:-1] + "in")
    cands |= more
    for c in cands:
        how = None
        if in_h(c):
            how = "word"
        else:
            # two members with a known final: rAjeSa = rAja + ISa (the best-scoring cut)
            import math
            bestc = None
            for i in range(2, len(c) - 1):
                for Ls, Rs in ((c[:i], c[i:]), (c[:i] + "a", "I" + c[i + 1:]) if c[i] == "e" else (None, None),
                               (c[:i] + "a", "a" + c[i + 1:]) if c[i] == "A" else (None, None),
                               (c[:i] + "a", "u" + c[i + 1:]) if c[i] == "o" else (None, None)):
                    if not Ls: continue
                    if Rs not in FN and not (Rs[-1:] in "AI" and Rs[:-1] + "a" in FN): continue
                    if Rs in SUFFIXY or len(Rs) < 3: continue
                    rb = Rs if Rs[-1:] not in "AI" else Rs[:-1] + "a"
                    if member_freq()[Rs] + member_freq()[rb] < 15: continue      # only usual name finals
                    lf = left_forms(Ls)
                    if not lf or len(Ls) < 3 or lf[0] in NEG: continue
                    if Ls[-1] not in VOW and lf[0] == Ls: continue          # dev-, ram- are roots, not stems
                    if join2(lf[0], Rs) != c: continue
                    v = math.log(1 + member_freq()[lf[0]]) + math.log(1 + member_freq()[Rs])
                    if bestc is None or v > bestc[0]: bestc = (v, "compound %s+%s" % (lf[0], Rs))
            if bestc and bestc[0] >= 4.0: how = bestc[1]
        if not how: continue
        if how == "word" and _bad_meaning(c): continue
        # the forward spelling must give back the English spelling
        sp = {s.lower() for g in ("M", "F") for s in spellings(slp_iast(_nom(c, g)))} | {s.lower() for s in spellings(slp_iast(c))}
        if c.endswith(("an", "in")):           # Hindi uses the compound form: Atharv(a), Brahm(a), Swami
            sp |= {s.lower() for s in spellings(slp_iast(c[:-1]))}
        if eng_l not in sp: continue
        if how == "word":
            sc = _name_score(c) + 2.0
        else:
            l, r = how.split()[1].split("+")
            import math
            sc = 0.5 * (math.log(1 + member_freq()[l]) + math.log(1 + member_freq()[r])) - 0.5
        sc -= 0.05 * sum(1 for ch in c if ch in "wqRzN")
        out[c] = (how, sc)
    res = sorted(((k, v[0], v[1]) for k, v in out.items()), key=lambda x: -x[2])
    if hindi and (not res or (res[0][1] != "word" and res[0][2] < 3.0)):
        h = find_hindi(eng)
        if h: res = h + [r for r in res if r[0] not in {x[0] for x in h}]
    seen, out2 = set(), []
    for r in res:
        if r[0] in seen or (r[0][-1] not in VOW and r[0][-1] not in "nst" and len(res) > 1): continue
        seen.add(r[0]); out2.append(r)
    return out2


# Hindi forms of usual first members (Jai = jaya, Yash = yaSas, Gyan = jYAna, Brij = vraja ...)
HINDI_PRE = {"jai": "jaya", "jay": "jaya", "jaya": "jaya", "yash": "yaSas", "yasho": "yaSas", "gyan": "jYAna", "gyana": "jYAna",
             "prem": "prema", "dharm": "Darma", "dharam": "Darma", "karm": "karma", "ram": "rAma", "shyam": "SyAma",
             "dev": "deva", "raj": "rAja", "har": "hari", "hari": "hari", "brij": "vraja", "braj": "vraja",
             "sukh": "suKa", "gur": "guru", "dhan": "Dana", "jag": "jagat", "nav": "nava", "bal": "bala",
             "kul": "kula", "param": "parama", "amar": "amara", "ved": "veda", "sat": "sat", "shiv": "Siva",
             "vishnu": "vizRu", "vishwa": "viSva", "vish": "viSva", "krishna": "kfzRa", "krish": "kfzRa",
             "gopal": "gopAla", "lakshmi": "lakzmI", "laxmi": "lakzmI", "shri": "SrI", "sri": "SrI", "shree": "SrI",
             "chandra": "candra", "chand": "candra", "surya": "sUrya", "dharmendra": "Darmendra", "om": "om",
             "anand": "Ananda", "ved": "veda", "jeev": "jIva", "jiv": "jIva", "dhruv": "Druva", "rudra": "rudra",
             "gaj": "gaja", "ish": "ISa", "mahi": "mahI", "kam": "kAma", "kamal": "kamala", "mukund": "mukunda",
             "nand": "nanda", "bhagwan": "Bagavat", "bhagvan": "Bagavat", "dayal": "dayAlu", "kripa": "kfpA",
             "ratn": "ratna", "ratan": "ratna", "hem": "hema", "son": "svarRa", "gyaan": "jYAna", "tej": "tejas",
             "man": "manas", "mano": "manas", "chandr": "candra", "ravi": "ravi", "shubh": "SuBa", "punya": "puRya",
             "satya": "satya", "nitya": "nitya", "rishi": "fzi", "rushi": "fzi", "indra": "indra"}
HINDI_SUF = {"chand": "candra", "dev": "deva", "das": "dAsa", "dass": "dAsa", "nath": "nATa", "pal": "pAla",
             "lal": "lAla", "kumar": "kumAra", "prakash": "prakASa", "jeet": "jit", "jit": "jit", "veer": "vIra",
             "vir": "vIra", "raj": "rAja", "ram": "rAma", "anand": "Ananda", "nand": "nanda", "mohan": "mohana",
             "kishor": "kiSora", "kishore": "kiSora", "dutt": "datta", "datt": "datta", "vardhan": "varDana",
             "deep": "dIpa", "dip": "dIpa", "jyoti": "jyotis", "priya": "priya", "kant": "kAnta", "kanth": "kaRWa",
             "pati": "pati", "esh": "ISa", "eshwar": "ISvara", "ishwar": "ISvara", "endra": "indra", "inder": "indra",
             "mani": "maRi", "bhushan": "BUzaRa", "shekhar": "SeKara", "sharan": "SaraRa", "kiran": "kiraRa",
             "prasad": "prasAda", "swaroop": "svarUpa", "swarup": "svarUpa", "murti": "mUrti", "murthy": "mUrti",
             "narayan": "nArAyaRa", "gopal": "gopAla", "shankar": "SaMkara", "sagar": "sAgara", "vati": "vatI",
             "wati": "vatI", "bala": "bAlA", "lata": "latA", "rekha": "reKA", "mala": "mAlA", "devi": "devI",
             "rani": "rAjYI", "kumari": "kumArI", "prabha": "praBA", "lakshmi": "lakzmI", "shree": "SrI", "sri": "SrI",
             "ansh": "aMSa", "vansh": "vaMSa", "dhar": "Dara", "dhara": "Dara", "tosh": "tozaRa", "veni": "veRI"}


def find_hindi(eng):
    """Hindi-style compounds: a known first member in its Hindi form + a known final (Jaidev = jaya + deva)."""
    e = re.sub(r"[^a-z]", "", eng.lower())
    from expand import join2 as j2
    out = []
    for k in sorted(HINDI_PRE, key=len, reverse=True):
        if not e.startswith(k) or len(e) - len(k) < 2: continue
        rest = e[len(k):]
        rests = []
        if rest in HINDI_SUF: rests.append((HINDI_SUF[rest], "Hindi form"))
        for r, how, sc in find(rest, schwa=True, hindi=False)[:2]:
            if how == "word" and sc >= 3 and len(r) >= 3: rests.append((r, "word"))
        for r, how in rests:
            st = j2(HINDI_PRE[k], r)
            if st: out.append((st, "Hindi compound %s+%s" % (HINDI_PRE[k], r), 2.5))
        if out: break
    if not out:
        for k in sorted(HINDI_SUF, key=len, reverse=True):
            if not e.endswith(k) or len(e) - len(k) < 2: continue
            first = e[:-len(k)]
            fs = [(HINDI_PRE[first], 3)] if first in HINDI_PRE else [(r, sc) for r, how, sc in find(first, schwa=True, hindi=False)[:1] if how == "word" and sc >= 3]
            for f, sc in fs:
                st = j2(f, HINDI_SUF[k])
                if st: out.append((st, "Hindi compound %s+%s" % (f, HINDI_SUF[k]), 2.4))
            if out: break
    return out


BAD = re.compile(r"\b(disease|sickness|sick|illness|poison|death|dead|corpse|sin|sinful|grief|sorrow|pain|enemy|"
                 r"out-?caste|degraded|low|vile|wicked|thief|robber|mute|dumb|blind|deaf|lame|fool|stupid|"
                 r"ugly|fear|terror|calamity|misfortune|demon|goblin|vomit|excrement|urine|leprosy)\b", re.I)


def _bad_meaning(slp):
    """True if the first (non-name) meaning of the word is unkind or sad (āmaya 'disease', niṣāda 'out-caste')."""
    from indic_lemmas import word_meaning
    g = word_meaning(mw().get(slp, []))
    return bool(BAD.search(g[:80]))


def _nom(s, g):
    from indic_lemmas import nominative
    return nominative(s, g)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for w in sys.argv[1:]:
        r = find(w)
        print(w, [(slp_iast(a), b, round(c, 2)) for a, b, c in r[:5]])
