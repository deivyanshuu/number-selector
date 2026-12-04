"""Devanagari / IAST / SLP1 helpers and popular English spelling rules."""
import re, unicodedata

VIRAMA = "्"
CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ṅ",
    "च": "c", "छ": "ch", "ज": "j", "झ": "jh", "ञ": "ñ",
    "ट": "ṭ", "ठ": "ṭh", "ड": "ḍ", "ढ": "ḍh", "ण": "ṇ",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "v", "ळ": "ḷ",
    "श": "ś", "ष": "ṣ", "स": "s", "ह": "h",
}
VOWELS = {"अ": "a", "आ": "ā", "इ": "i", "ई": "ī", "उ": "u", "ऊ": "ū", "ऋ": "ṛ", "ॠ": "ṝ",
          "ऌ": "ḷ", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au"}
MATRAS = {"ा": "ā", "ि": "i", "ी": "ī", "ु": "u", "ू": "ū", "ृ": "ṛ",
          "ॄ": "ṝ", "ॢ": "ḷ", "े": "e", "ै": "ai", "ो": "o", "ौ": "au"}
OTHER = {"ं": "ṃ", "ः": "ḥ", "ँ": "m̐", "ऽ": "'", "ॐ": "oṃ"}
STRIP = re.compile("[॒॑᳐-᳿꣠-ꣿ‌‍]")  # Vedic accents, ZWJ/ZWNJ


def clean(s):
    s = unicodedata.normalize("NFC", s)
    s = s.replace("़", "")  # nukta (not used in Sanskrit)
    return STRIP.sub("", s)


def deva_to_iast(s):
    s = clean(s)
    out, i = [], 0
    while i < len(s):
        ch = s[i]
        if ch in CONS:
            out.append(CONS[ch])
            nxt = s[i + 1] if i + 1 < len(s) else ""
            if nxt == VIRAMA:
                i += 2; continue
            if nxt in MATRAS:
                out.append(MATRAS[nxt]); i += 2; continue
            out.append("a"); i += 1; continue
        if ch in VOWELS: out.append(VOWELS[ch])
        elif ch in OTHER: out.append(OTHER[ch])
        elif ch in MATRAS: out.append(MATRAS[ch])
        elif "०" <= ch <= "९": out.append(str(ord(ch) - 0x966))
        else: out.append(ch)
        i += 1
    r = "".join(out)
    # disambiguate a+i / a+u written with separate vowel letters (rare in names)
    return r


# ---------- SLP1 (used by the Cologne dictionaries) ----------
SLP_V = {"a": "अ", "A": "आ", "i": "इ", "I": "ई", "u": "उ", "U": "ऊ", "f": "ऋ", "F": "ॠ", "x": "ऌ",
         "e": "ए", "E": "ऐ", "o": "ओ", "O": "औ"}
SLP_M = {"a": "", "A": "ा", "i": "ि", "I": "ी", "u": "ु", "U": "ू", "f": "ृ",
         "F": "ॄ", "x": "ॢ", "e": "े", "E": "ै", "o": "ो", "O": "ौ"}
SLP_C = {"k": "क", "K": "ख", "g": "ग", "G": "घ", "N": "ङ", "c": "च", "C": "छ", "j": "ज", "J": "झ", "Y": "ञ",
         "w": "ट", "W": "ठ", "q": "ड", "Q": "ढ", "R": "ण", "t": "त", "T": "थ", "d": "द", "D": "ध", "n": "न",
         "p": "प", "P": "फ", "b": "ब", "B": "भ", "m": "म", "y": "य", "r": "र", "l": "ल", "v": "व", "S": "श",
         "z": "ष", "s": "स", "h": "ह", "L": "ळ"}
SLP_O = {"M": "ं", "H": "ः", "~": "ँ", "'": "ऽ"}


def slp1_to_deva(s):
    out, prev_cons = [], False
    for ch in s:
        if ch in SLP_C:
            if prev_cons: out.append(VIRAMA)
            out.append(SLP_C[ch]); prev_cons = True
        elif ch in SLP_V:
            out.append(SLP_M[ch] if prev_cons else SLP_V[ch]); prev_cons = False
        elif ch in SLP_O:
            if prev_cons: out.append(VIRAMA)
            out.append(SLP_O[ch]); prev_cons = False
        else:
            if prev_cons: out.append(VIRAMA)
            out.append(ch); prev_cons = False
    if prev_cons: out.append(VIRAMA)
    return "".join(out)


# ---------- popular English spelling ----------
def _anusvara(m):
    nxt = m.group(1)
    if nxt and nxt[0] in "pbm": return "m" + nxt
    if nxt and nxt[0] in "kgcjṭḍtdnñṅṇ": return "n" + nxt
    return "m" + nxt


def iast_to_english(s, cap=True, w_after_consonant=True):
    """Common English spelling used in Indian name books (no diacritics):
    ā→a, ī→i, ū→u, ṛ→ri, ś/ṣ→sh, c→ch, ch→chh, ṭ/ḍ/ṇ/ṅ/ñ→t/d/n, ṃ→n/m, final ḥ dropped."""
    s = s.replace("'", "").replace("m̐", "n")
    s = re.sub(r"ṃ([a-zāīūṛṝḷṅñṭḍṇśṣḥ]*)", _anusvara, s)
    s = s.replace("ḥ", "h")
    s = re.sub(r"h\b", lambda m: "", s) if False else s
    s = re.sub(r"(?<=[aāiīuūeo])h$", "", s)           # final visarga
    s = s.replace("ch", "chh").replace("c", "ch")
    s = s.replace("chhh", "chh")
    for a, b in [("ā", "a"), ("ī", "i"), ("ū", "u"), ("ṝ", "ri"), ("ṛ", "ri"), ("ḷ", "l"),
                 ("ś", "sh"), ("ṣ", "sh"), ("ṭ", "t"), ("ḍ", "d"), ("ṇ", "n"), ("ṅ", "n"), ("ñ", "n")]:
        s = s.replace(a, b)
    if w_after_consonant:   # popular usage: Saraswati, Ishwar, Swami, Dwarka, Jwala, Vishwa
        s = re.sub(r"([sdtjhk])v", lambda m: m.group(1) + "w", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:1].upper() + s[1:] if cap and s else s


def short_form(eng, iast):
    """Hindi-style spelling that drops the final short -a of a word (Keshava → Keshav).
    Offered only when the IAST ends in a vowel + single consonant + short a (Mādhava → Madhav),
    or a nasal + stop cluster + a (Govinda → Govind). Clusters like ṣṇa, tra, rya keep the a
    (Krishna, Mitra, Surya), as do one-syllable-stem names."""
    w = iast.split(" ")[-1]
    V = "aāiīuūṛṝeo"
    C1 = r"(kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|[kgcjṭḍtdnpbmyrlvśṣshṇ])"
    single = re.search(rf"[{V}]{C1}a$", w)
    nasal = re.search(r"[ṃnṇñṅm](kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|[kgcjṭḍtdpb])a$", w)
    if single and (w.endswith("ha") or (w.endswith("ya") and w[-3:-2] not in "aā") or "ṛ" in w[-4:]):
        single = None                       # Atīndriya, Mahotsāha, Parivṛḍha keep the -a
    if (single or nasal) and len(re.findall(rf"[{V}]", w)) >= 2:
        return eng[:-1]
    return ""
