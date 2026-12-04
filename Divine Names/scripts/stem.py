"""Turn a nāmāvali entry (dative case, e.g. केशवाय / विष्णवे / ललितायै) back into
   stem  (prātipadika, e.g. केशव / विष्णु / साक्षिन् / आत्मन्) and
   name  (the form used as a personal name = nominative without visarga: केशव / विष्णु / साक्षी / आत्मा).
Ambiguous endings are resolved with the Monier-Williams / Apte headword index."""
import re

V = "्"                       # virama
MATRA = set("ािीुूृॄेैोौ")
CONS = set("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ")


def is_cons(ch): return ch in CONS


def cands_dative(w):
    """Candidate (stem, name, rule) triples for one dative word, best guess first."""
    C = []
    def a(stem, name, rule): C.append((stem, name, rule))
    n = len(w)
    p = lambda k: w[-k] if n >= k else ""      # char k from the end
    # ---- feminine ----
    if w.endswith("स्यै") and re.search(r"(^|पर|त्)(सर्व|एक|पर|विश्व|य|अन्य|अपर)स्यै$", w):
        a(w[:-4] + "ा", w[:-4] + "ा", "f.pron")
    elif w.endswith("ायै"):                      a(w[:-2], w[:-2], "f.ā")
    elif w.endswith("ियै"):                      a(w[:-3] + "ी", w[:-3] + "ी", "f.ī(monosyll.)")
    elif w.endswith(V + "यै"):
        b = w[:-3]
        # -inī, -vatī/-matī, -trī, -ānī, -īyasī are always ī;  -ti/-dhi/-ṣṭi nouns are usually i-stems
        if re.search(r"(त|ध|ष्ट|ष्ठ|द्ध)$", b) and not re.search(r"(वत|मत)$", b):
            a(b + "ि", b + "ि", "f.i"); a(b + "ी", b + "ी", "f.ī")
        else:
            a(b + "ी", b + "ी", "f.ī")
    elif w.endswith("ुवै") or w.endswith("ूवै"): a(w[:-3] + "ू", w[:-3] + "ू", "f.ū(monosyll.)")
    elif w.endswith(V + "वै"):
        b = w[:-3]
        a(b + "ू", b + "ू", "f.ū"); a(b + "ु", b + "ु", "f.u")
    elif w.endswith("यै") and n > 2 and is_cons(p(3)):   # e.g. शक्तये-type written यै (rare)
        a(w[:-2] + "ि", w[:-2] + "ि", "f.i(-ayai)")
    # ---- masculine / neuter ----
    elif w.endswith("स्मै"):                     a(w[:-4], w[:-4], "m.pron")
    elif w.endswith("ाय"):                       a(w[:-2], w[:-2], "m.a")
    elif w.endswith("िये") and n > 3:                  # masc. monosyllabic -ī (उदारधिये → उदारधी, अनन्तश्रिये)
        a(w[:-3] + "ी", w[:-3] + "ी", "m.ī(monosyll.)")
    elif w.endswith(V + "ये") and n > 3:               # masc. -ī stems (अग्रण्ये → अग्रणी)
        a(w[:-3] + "ी", w[:-3] + "ी", "m.ī")
    elif w.endswith("ुवे") and n > 3:                  # masc. -bhū (स्वयम्भुवे → स्वयम्भू)
        a(w[:-3] + "ू", w[:-3] + "ू", "m.ū")
    elif w.endswith("ये") and n > 2 and is_cons(p(3)):
        a(w[:-2] + "ि", w[:-2] + "ि", "m.i")
    elif w.endswith("वे") and n > 2 and is_cons(p(3)):
        a(w[:-2] + "ु", w[:-2] + "ु", "m.u")
    elif w.endswith(V + "रे") and n > 3:
        b = w[:-3]
        a(b + "ृ", b + "ा", "ṛ-stem")
    elif w.endswith("ते") and n > 2:
        b = w[:-2]
        if is_cons(p(3)) and p(3) in "मव":       # -mat / -vat
            a(b + "त्", b + "ान्", "mat/vat"); a(b + "त्", b + "त्", "t-stem")
        elif is_cons(p(3)) and b.endswith("मह"):
            a(b + "त्", b + "ान्", "mahat")
        else:
            a(b + "त्", b + "त्", "t-stem")
    elif (w.endswith("णे") or w.endswith("ने")) and n > 2:
        b, nas = w[:-2], w[-2]
        if b.endswith("ि"):
            a(b + "न्", b[:-1] + "ी", "in-stem")
        elif b.endswith("ु"):
            a(b, b, "n.u")
        elif b.endswith("घ" + V) and w.endswith("ने"):  # -han (दैत्यघ्ने → दैत्यहन् / दैत्यहा)
            a(b[:-2] + "हन्", b[:-2] + "हा", "han-stem")
        elif b.endswith(V):                      # syncopated -an (पूष्णे, मूर्ध्ने, धाम्ने)
            st = b[:-1] + "न्"
            a(st, neuter_an(st) or b[:-1] + "ा", "an-stem(sync.)")
        else:
            st = b + "न्"
            a(st, neuter_an(st) or b + "ा", "an-stem")
    elif w.endswith("ज्ञे"):                      a(w[:-3] + "जन्", w[:-3] + "जा", "rājan")
    elif w.endswith("से") and n > 2:
        b = w[:-2]
        a(b + "स्", b + "स्", "s-stem")
    elif w.endswith("षे") and n > 2:
        b = w[:-2]
        if b.endswith("ि") or b.endswith("ु"):
            a(b + "स्", b + "स्", "is/us-stem"); a(b + "ष्", b + "ष्", "ṣ-stem")
        else:
            a(b + "ष्", b + "ष्", "ṣ-stem")
    elif w.endswith("े") and n > 1 and is_cons(p(2)):
        b = w[:-1]
        a(b + V, cons_nominative(b + V), "cons-stem")
    if not C:
        a(w, w, "unchanged")
    return C


NEUTER_AN = ("धामन्", "नामन्", "कर्मन्", "जन्मन्", "वेश्मन्", "सद्मन्", "चर्मन्", "वर्त्मन्", "व्योमन्", "लोमन्",
             "रोमन्", "सामन्", "दामन्", "भस्मन्", "वर्मन्", "हेमन्", "प्रेमन्", "शर्मन्", "छद्मन्", "पद्मन्")
def neuter_an(stem):
    """Neuter -man stems: nominative ends in -a (परंधाम), not -ā."""
    for e in NEUTER_AN:
        if stem.endswith(e): return stem[:-2]
    return None


def cons_nominative(stem):
    """Nominative (pausa) of consonant stems: वाच्→वाक्, विराज्→विराट्, तत्त्वविद्→तत्त्ववित्."""
    if re.search(r"(राज्|भ्राज्)$", stem): return stem[:-2] + "ट्"
    if stem.endswith(("च्", "ज्")): return stem[:-2] + "क्"
    if stem.endswith(("द्", "ध्")): return stem[:-2] + "त्"
    if stem.endswith(("दृश्", "स्पृश्")): return stem[:-2] + "क्"
    if stem.endswith(("श्", "ष्")): return stem[:-2] + "ट्"
    if stem.endswith("भ्"): return stem[:-2] + "प्"
    if stem.endswith("ह्"): return stem[:-2] + "ट्"
    return stem


def is_dative(w):
    return bool(re.search(r"(ाय|स्मै|ै|े)$", w))


def strip_nom(w):
    """Nominative token (Lalitā stotra) → name form: drop visarga, fix sandhi-final forms."""
    w = re.sub(r"(ः|र्)$", "", w)                     # visarga, or visarga-sandhi -r (अष्टमूर्तिर्)
    w = re.sub(r"(ो|ा)$", lambda m: m.group(1), w)
    return w


def join_split_compound(words):
    """Wikisource lists sometimes split one compound with spaces (वायु पुत्राय).  Join a word to the next
    when it is an uninflected stem (no case ending), keep genuine phrases (मुक्तानां परमायै गतये)."""
    out = []
    for w in words:
        if out and not re.search(r"(ं|ः|म्|स्य|ानाम्|ाय|ै|े)$", out[-1]):
            out[-1] = out[-1] + w
        else:
            out.append(w)
    return out
