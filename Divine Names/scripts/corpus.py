"""Word index of the GRETIL texts in sources/gretil/corpus (Mahābhārata, Rāmāyaṇa, Harivaṃśa,
Bhāgavata, Viṣṇu, Liṅga, Śiva, Skanda, Brahmāṇḍa, Mārkaṇḍeya Purāṇas, Kālidāsa, Jayadeva,
Buddhist stotras and avadānas, Rājanighaṇṭu, ...).

attested(stem) -> name of the first text where a word begins with the stem followed by a case
ending, a sandhi form, or a further compound member; None if not found.
"""
import bisect, os, pickle, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "..", "sources", "gretil", "corpus")
CACHE = os.path.join(HERE, "..", "work", "corpus_tokens.pkl")

_I2S = [("ṝ", "F"), ("ṛ", "f"), ("ḹ", "X"), ("ḷ", "x"), ("ai", "E"), ("au", "O"), ("kh", "K"), ("gh", "G"),
        ("ch", "C"), ("jh", "J"), ("ṭh", "W"), ("ḍh", "Q"), ("th", "T"), ("dh", "D"), ("ph", "P"), ("bh", "B"),
        ("ā", "A"), ("ī", "I"), ("ū", "U"), ("ṅ", "N"), ("ñ", "Y"), ("ṭ", "w"), ("ḍ", "q"), ("ṇ", "R"),
        ("ś", "S"), ("ṣ", "z"), ("ṃ", "M"), ("ṁ", "M"), ("ḥ", "H"), ("'", "")]
_TOK = re.compile(r"[a-zāīūṛṝḷḹṅñṭḍṇśṣṃṁḥ']+")


def iast_to_slp1(s):
    s = unicodedata.normalize("NFC", s.lower())
    for a, b in _I2S:
        s = s.replace(a, b)
    return s


_T = None


def tokens():
    """Sorted list of (token, text-number) and the list of text names."""
    global _T
    if _T is not None:
        return _T
    if os.path.exists(CACHE):
        _T = pickle.load(open(CACHE, "rb")); return _T
    best = {}
    names = sorted(os.listdir(DIR))
    for k, fn in enumerate(names):
        txt = open(os.path.join(DIR, fn), encoding="utf-8", errors="replace").read()
        txt = re.sub(r"<[^>]+>", " ", txt)
        txt = re.sub(r"[//|]+", " ", txt)
        for t in _TOK.findall(unicodedata.normalize("NFC", txt.lower())):
            s = iast_to_slp1(t)
            if len(s) > 2 and s not in best:
                best[s] = k
    lst = sorted(best.items())
    _T = ([t for t, _ in lst], [k for _, k in lst], names)
    pickle.dump(_T, open(CACHE, "wb"))
    return _T


ENDINGS = {"", "H", "m", "M", "s", "S", "z", "r", "o", "O", "e", "Ani", "Aya", "asya", "ena", "eRa", "At", "AH",
           "An", "AnAm", "ARAm", "EH", "ezu", "eByaH", "ayoH", "Ay", "AyAH", "AyE", "AyAm", "Ayai", "ADyAm",
           "yAH", "yE", "yAm", "yai", "Im", "iH", "eH", "ayaH", "aye", "ina", "iRA", "inA", "ayA", "ane", "aRe",
           "AnaH", "AraH", "A", "I", "aH", "ad", "ac", "aS", "aMs", "ena", "aya", "ena", "As"}


def attested(stem):
    """Text where the stem occurs as a word (any case ending) or as the first part of a longer compound."""
    toks, src, names = tokens()
    st = stem
    cands = [st]
    if st[-1:] in "IA": cands.append(st[:-1])           # kamalAkzI -> kamalAkzyAH, sItA -> sIte
    if st.endswith("an"): cands.append(st[:-1])          # rAjan -> rAjA, rAjYaH
    if st.endswith("in"): cands.append(st[:-1])          # svAmin -> svAmI
    if st.endswith(("at", "as", "is", "us")): cands.append(st[:-1])
    if st.endswith("f"): cands.append(st[:-1])           # DAtf -> DAtA, DAtre
    for c in cands:
        i = bisect.bisect_left(toks, c)
        while i < len(toks) and toks[i].startswith(c):
            rest = toks[i][len(c):]
            if c == st or len(rest) <= 4 or len(c) >= 7:
                if c != st and not (rest[:1] in "AIUeEoOyrvmHaiMn" or rest == ""):
                    i += 1; continue
                if len(rest) <= 5 or len(c) >= 7:
                    return names[src[i]]
            i += 1
    return None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t = tokens()
    print(len(t[0]), "distinct word forms")
    for w in sys.argv[1:]:
        print(w, attested(w))
