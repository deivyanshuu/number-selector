"""English spellings of an Indic (IAST) name: the standard one and the variants people really use.

The same rules run in the Name finder (JavaScript port in naam-ank-studio.html, function spellIndic);
keep the two in step. Each spelling carries the codes of the rules it used:

  (none) standard name-book spelling, as in the master list (Keshava, Saraswati, Lakshmi)
  H  Hindi spelling: short a not pronounced in Hindi is dropped (Keshav, Navneet, Jagdish, Kamla)
  T  South Indian spelling: dental t written th (Geetha, Preethi, Prashanth, Adithya)
  S  ś written s (Siva, Sri, Srinivas, Sankar)
  X  kṣ written x (Laxmi, Dixit, Laxman, Dax)
  G  jñ written gy or gn (Gyan, Gnana, Vignesh) instead of jn
  W  v after a consonant kept as v (Saravati → Sarasvati, Ishvar, Satvik) instead of w
  C  chh written ch (Chaya for Chhaya)
  O  au written ou or ow (Sourav, Gowri, Sowmya)
  R  ṛ written ru (Rushi, Hrushikesh, Amrut) - Marathi and Gujarati usage
  A  ā written aa, ī written ee, ū written oo (Aarav, Deepak, Pooja, Shree)
  N  anusvāra before s, ś, ṣ, h written n (Vansh, Hansa, Shivansh) instead of m

At most MAX_SITES changes of the S X G W C O R A N kinds are combined in one spelling, and at most two
doubled vowels, so the spellings stay ones that people write.
"""
import itertools, re

MAX_SITES = 3
MAX_A = 2
VOW = ["ai", "au", "a", "ā", "i", "ī", "u", "ū", "ṛ", "ṝ", "ḷ", "e", "o"]
CON = ["kṣ", "jñ", "kh", "gh", "ch", "jh", "ṭh", "ḍh", "th", "dh", "ph", "bh",
       "k", "g", "ṅ", "c", "j", "ñ", "ṭ", "ḍ", "ṇ", "t", "d", "n", "p", "b", "m", "y", "r", "l", "v", "ś", "ṣ", "s", "h", "ḻ"]
OTH = ["ṃ", "ḥ", "m̐", "'"]
BASE = {"a": "a", "ā": "a", "i": "i", "ī": "i", "u": "u", "ū": "u", "ṛ": "ri", "ṝ": "ri", "ḷ": "l", "e": "e",
        "ai": "ai", "o": "o", "au": "au",
        "kṣ": "ksh", "jñ": "jn", "kh": "kh", "gh": "gh", "ch": "chh", "jh": "jh", "ṭh": "th", "ḍh": "dh", "th": "th",
        "dh": "dh", "ph": "ph", "bh": "bh", "k": "k", "g": "g", "ṅ": "n", "c": "ch", "j": "j", "ñ": "n", "ṭ": "t",
        "ḍ": "d", "ṇ": "n", "t": "t", "d": "d", "n": "n", "p": "p", "b": "b", "m": "m", "y": "y", "r": "r", "l": "l",
        "v": "v", "ś": "sh", "ṣ": "sh", "s": "s", "h": "h", "ḻ": "l"}
TOKS = sorted(VOW + CON + OTH, key=len, reverse=True)


def tokenize(w):
    out, i = [], 0
    while i < len(w):
        for t in TOKS:
            if w.startswith(t, i):
                out.append(t); i += len(t); break
        else:
            out.append(w[i]); i += 1
    return out


def is_v(t): return t in VOW
def is_c(t): return t in CON


def schwa_drop(toks, final_ok):
    """Hindi schwa deletion (Ohala): delete short a in V C _ C V, right to left; final a per short_form rule.
    Returns the set of token indexes whose 'a' is silent."""
    drop = set()
    n = len(toks)
    def vowel_at(i):
        return 0 <= i < n and is_v(toks[i]) and i not in drop
    if final_ok:
        drop.add(n - 1)
    for i in range(n - 2, 0, -1):
        if toks[i] != "a" or i in drop:
            continue
        # environment: V C a C V  (single consonants either side)
        if i - 2 >= 0 and is_c(toks[i - 1]) and vowel_at(i - 2) and i + 2 < n and is_c(toks[i + 1]) and vowel_at(i + 2):
            if toks[i + 1] == "h" and toks[i - 1] in ("k", "g", "c", "j", "t", "d", "p", "b", "s", "ṭ", "ḍ"):
                continue      # would read as kh, gh, th, sh ... (Rajahamsa keeps its a)
            drop.add(i)
    return drop


def final_drop_ok(iast):
    """Same test as sanskrit.short_form: the final short a is dropped in Hindi spelling."""
    w = iast.split(" ")[-1]
    V = "aāiīuūṛṝeo"
    C1 = r"(kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|[kgcjṭḍtdnpbmyrlvśṣshṇ])"
    single = re.search(rf"[{V}]{C1}a$", w)
    nasal = re.search(r"[ṃnṇñṅm](kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|[kgcjṭḍtdpb])a$", w) or re.search(r"ṃ[śṣsh]a$", w) or re.search(r"[aāiīuūeo]rva$", w)
    plain_h = re.search(r"(?<![kgcjṭḍtdpb])ha$", w)
    if single and (plain_h or (w.endswith("ya") and w[-3:-2] not in "aā") or "ṛ" in w[-4:]):
        single = None
    return bool((single or nasal) and len(re.findall(rf"[{V}]", w)) >= 2)


def _anusvara(nxt):
    if nxt and nxt[0] in "pbm": return "m"
    if nxt and nxt[0] in "kgcjṭḍtdnñṅṇ": return "n"
    return "m"


def sites_and_render(iast):
    """Split a one-word IAST name into slots. Each slot is a list of (text, code) options, standard first."""
    w = iast.lower().replace("'", "").replace("m̐", "ṃ")
    toks = tokenize(w)
    slots = []
    n = len(toks)
    for i, t in enumerate(toks):
        prev = toks[i - 1] if i else ""
        nxt = toks[i + 1] if i + 1 < n else ""
        if t == "ṃ":
            if nxt in ("ś", "ṣ", "s", "h"):
                slots.append([("m", ""), ("n", "N")]); continue      # Vamsha / Vansh, Hamsa / Hansa
            slots.append([(_anusvara(BASE.get(nxt, nxt)), "")]); continue
        if t == "ḥ":
            slots.append([("" if i == n - 1 else "h", "")]); continue
        if t not in BASE:
            slots.append([(t, "")]); continue
        b = BASE[t]
        opts = [(b, "")]
        if t == "ā": opts.append(("aa", "A"))
        elif t == "ī": opts.append(("ee", "A"))
        elif t == "ū": opts.append(("oo", "A"))
        elif t == "ṛ": opts.append(("ru", "R"))
        elif t == "ś": opts.append(("s", "S"))
        elif t == "kṣ": opts.append(("x", "X"))
        elif t == "jñ": opts += [("gy", "G"), ("gn", "G")]
        elif t == "ch": opts.append(("ch", "C"))
        elif t == "c" and nxt == "ch": opts += [("", "C"), ("c", "C")]   # Ichha, Iccha for icchā
        elif t == "au": opts += [("ou", "O"), ("ow", "O")]
        elif t == "v" and prev in BASE and BASE[prev][-1] in "sdtjhk":
            # standard spelling writes w here (Saraswati, Ishwar, Dwarka, Dhwani, Satwik)
            opts = [("w", ""), ("v", "W")]
        slots.append(opts)
    return toks, slots


def _join(parts):
    s = "".join(parts)
    s = s.replace("chchh", "chchh")
    return s


def spellings(iast, max_sites=MAX_SITES):
    """All spellings of a one-word IAST name: {Spelling: codes}. The standard spelling has codes ''."""
    out = {}
    toks, slots = sites_and_render(iast)
    if not toks:
        return out
    var_idx = [i for i, s in enumerate(slots) if len(s) > 1]
    fd = final_drop_ok(iast) and toks[-1] == "a"
    hindi_drop = schwa_drop(toks, fd)
    styles = [("", set())]
    if fd:
        styles.append(("H", {len(toks) - 1}))         # short form: final a only (Keshav, Govind)
    if hindi_drop and hindi_drop != {len(toks) - 1}:
        styles.append(("H", hindi_drop))              # Hindi: medial a too (Navneet, Jagdish, Kamla)
    has_t = any(t == "t" for t in toks)
    n_t = len(toks)
    for k in range(0, min(max_sites, len(var_idx)) + 1):
        for combo in itertools.combinations(var_idx, k):
            choice_lists = [range(1, len(slots[i])) for i in combo]
            for picks in itertools.product(*choice_lists):
                sel = dict(zip(combo, picks))
                if sum(1 for i in combo if slots[i][sel[i]][1] == "A") > MAX_A:
                    continue
                codes = set(slots[i][sel[i]][1] for i in combo)
                for sty, drop in styles:
                    for south in ([False, True] if has_t else [False]):
                        parts = []
                        for i, s in enumerate(slots):
                            txt = s[sel.get(i, 0)][0]
                            if i in drop and toks[i] == "a":
                                txt = ""
                            if south and toks[i] == "t":
                                txt = "th"
                            parts.append(txt)
                        if drop and (n_t - 2) in sel and toks[n_t - 2] == "ś" and (n_t - 1) in drop and slots[n_t - 2][sel[n_t - 2]][1] == "S":
                            continue
                        sp = _join(parts)
                        if not sp:
                            continue
                        sp = sp[0].upper() + sp[1:]
                        c = "".join(sorted(codes | ({sty} if sty else set()) | ({"T"} if south else set())))
                        if sp not in out or len(c) < len(out[sp]):
                            out[sp] = c
    # Hindi epenthesis: a final r + nasal cluster is spoken with an a between (Karan, Dharam, Karam)
    if re.search(r"r[ṇmn]a$", iast):
        for sp, c in list(out.items()):
            if re.search(r"r[nm]a$", sp):
                e = sp[:-2] + "a" + sp[-2]
                c2 = "".join(sorted(set(c) | {"H"}))
                if e not in out: out[e] = c2
    return out


def standard(iast):
    toks, slots = sites_and_render(iast)
    s = _join([sl[0][0] for sl in slots])
    return s[:1].upper() + s[1:]


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for w in sys.argv[1:]:
        sp = spellings(w)
        print(w, standard(w), len(sp))
        print("  ", ", ".join(f"{k}{'/' + v if v else ''}" for k, v in sorted(sp.items(), key=lambda x: (len(x[1]), x[0]))))
