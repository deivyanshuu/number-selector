"""Split a Sanskrit compound (SLP1 stem) into its members, undoing sandhi at the joins.

Members must be headwords of Monier-Williams or Apte. Monier-Williams' own split (its k2 field) is
used whenever the word is a headword with a split. Otherwise a search tries every join with the
sandhi rules below and keeps the split with the fewest, longest members.

split(slp) -> list of member stems (SLP1) or None
"""
import functools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

VOW = set("aAiIuUfFxeEoO")
VOICED = set("gGjJqQdDbByrlvhNYRnm") | VOW
PREFIXES = {"a", "an", "su", "dus", "dur", "nis", "nir", "pra", "vi", "sam", "saM", "ati", "aDi", "anu", "aBi", "upa",
            "pari", "prati", "ud", "ut", "ava", "ni", "mahA", "sat", "sa", "ku", "A", "apa", "api", "nir", "tri", "dvi",
            "su", "Sata", "sahasra", "eka"}

_H = None
_K2 = None


def _load():
    global _H, _K2
    if _H is None:
        from mwfull import load, load_ap
        mw = load(); ap = load_ap()
        _H = set(mw) | set(ap)
        _K2 = {}
        for k, ss in mw.items():
            for s in ss:
                if len(s["parts"]) > 1 and "".join(s["parts"]).replace("-", "") == k.replace("-", ""):
                    _K2.setdefault(k, s["parts"])
    return _H, _K2


def in_h(x):
    """Headword, or a regular feminine of one (-akzI < akza, -padI < pada, -vAsinI < vAsin, -DAtrI < DAtf)."""
    H, _ = _load()
    if x in H: return True
    if len(x) > 3 and x[-1] in "IA" and (x[:-1] + "a") in H: return True
    if x.endswith("inI") and (x[:-3] + "in") in H: return True
    if x.endswith("trI") and (x[:-3] + "tf") in H: return True
    if x.endswith("vatI") and (x[:-4] + "vat") in H: return True
    if x.endswith("matI") and (x[:-4] + "mat") in H: return True
    return False


def left_forms(L):
    """Stems that the compound-initial surface form L can stand for."""
    H, _ = _load()
    out = []
    def add(x):
        if x in H and x not in out: out.append(x)
    add(L)
    last = L[-1:] if L else ""
    if last == "a": add(L + "n")                     # rAja- < rAjan, Atma- < Atman
    if last == "i": add(L + "n")                     # svAmi- < svAmin
    if last == "o": add(L[:-1] + "as")               # mano- < manas
    if last == "H": add(L[:-1] + "s")                # manaH- < manas
    if last in "dncjlD" and len(L) > 1: add(L[:-1] + "t")   # jagad-, jagan-, sac-, taj-, tal- < t
    if last == "g": add(L[:-1] + "k")                # vAg- < vAc? (vAk) ; dig- < diS handled below
    if last == "g": add(L[:-1] + "S"); add(L[:-1] + "c")
    if last == "q": add(L[:-1] + "w"); add(L[:-1] + "z")
    if last == "b": add(L[:-1] + "p")
    if last in "MNYRn": add(L[:-1] + "m")            # saM- < sam
    if last == "r" and len(L) > 2: add(L[:-1] + "s")  # jyotir- < jyotis, Ayur- < Ayus
    if last in "Sz" and len(L) > 2: add(L[:-1] + "s")   # yaSaS-cand... < yaSas
    if L.endswith("ad") or L.endswith("at"): add(L[:-2] + "at")
    # a sandhi surface form (jagan-, vAg-, mano-) gives way to its stem when the stem is a word
    if len(out) > 1 and out[0] == L and last in "dngbqroHjDcSzMNYR":
        out = out[1:] + [L]
    return out


def _cands(s, i):
    """Ways to cut surface string s at position i: (left_surface, right_restored)."""
    out = [(s[:i], s[i:])]
    c = s[i] if i < len(s) else ""
    nxt = s[i + 1] if i + 1 < len(s) else ""
    co = {"A": [("a", "a"), ("a", "A"), ("A", "a"), ("A", "A")],
          "e": [("a", "i"), ("a", "I"), ("A", "i"), ("A", "I")],
          "o": [("a", "u"), ("a", "U"), ("A", "u"), ("A", "U")],
          "E": [("a", "e"), ("a", "E"), ("A", "e"), ("A", "E")],
          "O": [("a", "o"), ("a", "O"), ("A", "o"), ("A", "O")],
          "I": [("i", "i"), ("i", "I"), ("I", "i"), ("I", "I")],
          "U": [("u", "u"), ("u", "U"), ("U", "u"), ("U", "U")]}
    if c in co and i > 0:
        for l, r in co[c]:
            out.append((s[:i] + l, r + s[i + 1:]))
    if c == "o" and i > 0 and nxt in VOICED:          # manas + ja -> manoja
        out.append((s[:i] + "as", s[i + 1:]))
    if c == "a" and nxt == "r" and i > 0:            # mahA + fzi -> maharzi
        out.append((s[:i] + "a", "f" + s[i + 2:])); out.append((s[:i] + "A", "f" + s[i + 2:]))
    if i > 0 and nxt in VOW:
        if c == "y": out += [(s[:i] + "i", s[i + 1:]), (s[:i] + "I", s[i + 1:])]
        if c == "v": out += [(s[:i] + "u", s[i + 1:]), (s[:i] + "U", s[i + 1:])]
        if c == "r" and i > 0 and s[i - 1] not in VOW: out.append((s[:i] + "f", s[i + 1:]))
    if c == "C" and i > 0 and s[i - 1] == "c":       # tac-Civa < tat-Siva
        out.append((s[:i], "S" + s[i + 1:]))
    return out


def _cost(parts):
    c = 0.0
    for k, p in enumerate(parts):
        if k + 1 < len(parts) and p.endswith("m") and parts[k + 1][:1] in VOW: c += 0.8   # sarvam-antra: not a compound join
        c += 1.0
        if p in SHORT_OK: c += 0.1
        elif len(p) <= 2 and p not in PREFIXES: c += 1.5
        elif len(p) <= 3 and p not in PREFIXES: c += 0.4
    return c


def _k2cuts(s):
    """Surface positions where Monier-Williams cuts the word (its k2 field)."""
    H, K2 = _load()
    cuts, pos = set(), 0
    for p in K2.get(s, [])[:-1]:
        pos += len(p); cuts.add(pos)
    return cuts


@functools.lru_cache(maxsize=None)
def _best(s, depth=0, force=False):
    H, K2 = _load()
    best = None
    if in_h(s) and not force:
        best = ((s,), _cost([s]))
    if depth >= 5 or len(s) < 4:
        return best if best else (None, 99)
    k2 = _k2cuts(s)
    for i in range(2, len(s) - 1):
        for L, R in _cands(s, i):
            if len(R) < 2: continue
            lf = left_forms(L)
            if not lf: continue
            sub, sc = _best(R, depth + 1)
            if sub is None: continue
            parts = (lf[0],) + sub
            c = _cost(parts) - (0.3 if i in k2 else 0) + (0.15 if lf[0] != L else 0)
            if best is None or c < best[1] - 1e-9 or (abs(c - best[1]) < 1e-9 and len(parts[0]) > len(best[0][0])):
                best = (parts, c)
    return best if best else (None, 99)


SUFFIXY = {"ka", "ikA", "ika", "ya", "tva", "tA", "vat", "mat", "in", "ana", "ani", "aka", "ita", "iya", "Iya", "eya",
           "ra", "la", "va", "ma", "na", "ta", "kA", "um", "am", "Ana", "aRa", "ina", "ira", "ura", "uka", "ati", "iti", "ala", "ila"}
SHORT_OK = {"ISa", "ISI", "ISA", "aja", "ari", "Ija", "Isa", "uja", "Ana", "Asa", "Ata", "ja", "jA", "da", "dA", "ga",
            "pa", "BU", "sU", "nI", "jit", "vid", "dfS", "kft", "sTa", "han", "hA", "Bft", "Buj", "pAla"}
# vowel-initial compound finals (MW never marks a cut at a vowel join, so they are listed here)
VFINALS = {"indra", "ISa", "ISvara", "ISI", "ISvarI", "ISA", "akza", "akzI", "Atmaja", "AtmajA", "Ananda", "AnandA",
           "Anana", "AnanA", "Asya", "ADipa", "ADipati", "ADISa", "ADISvara", "ADISvarI", "ari", "Ayudha", "aja",
           "agraja", "anuja", "avatAra", "Akara", "Alaya", "AlayA", "ASraya", "ASrayA", "Asana", "Ambara", "amfta",
           "arRava", "anta", "antaka", "Adi", "ISvarI", "Ikzaka", "IkzaRa", "IkzaRA", "Ananda", "aMSa", "aMSu",
           "arka", "Abha", "AbhA", "aNga", "aNgI", "uttama", "uttamA", "udaya", "udbhava", "udBava", "agra", "agrajA",
           "anujA", "anuga", "Aditya", "aBaya", "Atman", "AtmA", "Arya", "AryA", "Ananta", "ambA", "ambikA",
           "ambuja", "aravinda", "ISAna", "Ikza", "indu", "uda", "AkAra", "AkftI", "AkfTi", "Avalya"}
_FREQ = None


def finals():
    global _FREQ
    if _FREQ is None:
        import json
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "mw_member_freq.json")
        d = json.load(open(f))
        _FREQ = set(d["finals"]) | VFINALS
    return _FREQ


def split(slp):
    """Members of a compound. A dictionary word is split only where MW splits it, or at a
    vowel join between two real words (nAgendra = nAga + indra); otherwise [word]. None if unknown."""
    H, K2 = _load()
    known = in_h(slp)
    if not known:
        m = re.sub(r"[NYRnm](?=[kKgGcCjJwWqQtTdDpPbB])", "M", slp)
        if m != slp and in_h(m): slp, known = m, True
    if not known:
        parts, c = _best(m, 0, True)
        if not parts and m != slp: parts, c = _best(slp, 0, True)
        return list(parts) if parts else None
    k2 = _k2cuts(slp)
    FN = finals()
    best = None
    for i in range(2, len(slp) - 1):
        for L, R in _cands(slp, i):
            if len(R) < 2: continue
            coalesced = (L != slp[:i]) or (R != slp[i:])
            exact = i in k2 or (coalesced and any(abs(i - k) <= 1 for k in k2))
            Rf = R if R in FN else (R[:-1] + "a" if R[-1:] in "IA" and (R[:-1] + "a") in FN else None)
            if not exact:
                # no MW cut here: a join with a known compound final (sItA-pati, nAga-indra)
                if len(L) < 3 or Rf is None or not in_h(R): continue
                if len(R) < 3: continue          # -ja, -da, -ga only where MW itself cuts the word
                if R in SUFFIXY or (len(R) < 4 and R not in SHORT_OK): continue
                sub = (R,)
            else:
                sub, sc = _best(R, 1)
                if sub is None: continue
            lf = left_forms(L)
            if not lf: continue
            parts = (lf[0],) + tuple(sub)
            if any(p in SUFFIXY for p in parts[1:]): continue
            c = _cost(parts) - (0.5 if exact else 0) - (0.3 if Rf else 0) + (0.15 if lf[0] != L else 0)
            if best is None or c < best[1]:
                best = (parts, c)
    return list(best[0]) if best else [slp]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from sanskrit import slp1_to_deva, deva_to_iast
    for w in sys.argv[1:]:
        p = split(w)
        print(w, p, [deva_to_iast(slp1_to_deva(x)) for x in p] if p else "")
