"""New name forms with the same meaning as a known name, by swapping a compound member for a
synonym (curation.py) and joining the members again with the sandhi rules of Sanskrit.

Every source name is first rebuilt from its members with join(); if the rebuild does not give
back the original word, the name is skipped (so a swap is never made on a wrong split).

Evidence of each new form:
  B  a headword of Monier-Williams or Apte (or a regular feminine of one)
  C  found in the GRETIL texts (corpus.attested)
  D  correct by grammar and meaning, but not found in these sources
(A = already a known name; such forms are recorded only as links between the names.)

Output: work/expansions.json  [[source index, SLP1 stem, gender, evidence, rule, text], ...]
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curation import FINALS, CONCEPTS, DEITY, HELD, RELATIONAL, ONLY_WITH, DEMONS
from segment import in_h
from corpus import attested
from indic_lemmas import nominative

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
VOW = "aAiIuUfFxXeEoO"
VOICED_C = set("gGjJqQdDbBNYRnmyrlvh")
NASAL = set("NYRnm")
CAP = 120
# prefixes and particles: a compound whose first part is one of these is not split for swapping
NOT_A_WORD = {"a", "an", "su", "dus", "dur", "duH", "nis", "nir", "niH", "pra", "vi", "sam", "saM", "ati", "aDi",
              "anu", "aBi", "upa", "pari", "prati", "ud", "ut", "ava", "ni", "sa", "ku", "A", "apa", "api", "sat",
              "ut", "aBi", "pro", "nI", "vy", "sva", "saha", "sah", "ka", "Ba", "aj"}          # new forms per source name at most


def cform(st):
    """Compound-initial form of a stem."""
    if st.endswith("an") and len(st) > 3 and st not in ("Bagavan",): return st[:-1]   # rAjan -> rAja
    if st.endswith("in") and len(st) > 3: return st[:-1]                           # svAmin -> svAmi
    return st


def join2(L, R):
    """Sandhi at the join of two compound members (SLP1)."""
    if not L: return R
    if not R: return L
    L = cform(L)
    a, b = L[-1], R[0]
    if a in VOW and b in VOW:
        if a in "aA":
            if b in "aA": return L[:-1] + "A" + R[1:]
            if b in "iI": return L[:-1] + "e" + R[1:]
            if b in "uU": return L[:-1] + "o" + R[1:]
            if b in "fF": return L[:-1] + "ar" + R[1:]
            if b in "eE": return L[:-1] + "E" + R[1:]
            if b in "oO": return L[:-1] + "O" + R[1:]
        if a in "iI":
            return (L[:-1] + "I" + R[1:]) if b in "iI" else (L[:-1] + "y" + R)
        if a in "uU":
            return (L[:-1] + "U" + R[1:]) if b in "uU" else (L[:-1] + "v" + R)
        if a == "f": return L[:-1] + "r" + R
        if a == "e": return L[:-1] + "ay" + R
        if a == "o": return L[:-1] + "av" + R
        if a == "E": return L[:-1] + "Ay" + R
        if a == "O": return L[:-1] + "Av" + R
    if a in VOW:
        if b == "C" and a in "aiuf": return L + "c" + R
        return L + R
    # consonant-final first member
    if L.endswith("as") and a == "s":
        st = L[:-2]
        if b in VOW: return (st + "o" + R[1:]) if b == "a" else None      # mana-Isvara: hiatus, not used
        if b in VOICED_C: return st + "o" + R
        if b in "cC": return st + "aS" + R
        if b in "tT": return st + "as" + R
        if b in "S": return st + "aS" + R
        return st + "aH" + R
    if a == "s" and L[-2:-1] in "iuIU":
        st = L[:-1]
        if b in VOW or b in VOICED_C:
            if b == "r": return st[:-1] + {"i": "I", "u": "U"}.get(st[-1], st[-1]) + R
            return st + "r" + R
        if b in "cC": return st + "S" + R
        if b in "tT": return st + "s" + R
        if b in "kKpP": return st + "z" + R
        return st + "H" + R
    if a in "td":
        st = L[:-1]
        if b in NASAL: return st + "n" + R
        if b in "cC": return st + "c" + R
        if b in "jJ": return st + "j" + R
        if b == "l": return st + "l" + R
        if b == "S": return st + "c" + "C" + R[1:]
        if b == "h": return st + "d" + "D" + R[1:]
        if b in VOW or b in VOICED_C: return st + "d" + R
        return st + "t" + R
    if a in "kcgj":
        st = L[:-1]
        if b in NASAL: return st + "N" + R
        if b == "h": return st + "g" + "G" + R[1:]
        if b in VOW or b in VOICED_C: return st + "g" + R
        return st + "k" + R
    if a == "m":
        return (L[:-1] + "M" + R) if b not in VOW else L + R
    if a == "n":
        if b in VOW: return L + R
        return L[:-1] + "M" + R if b not in NASAL else L + R
    if a == "r":
        if b not in VOW and L[-2:-1] in "iu": return L[:-2] + L[-2].upper() + "r" + R      # gir -> gIr-
        return L + R
    return L + R


def join(parts):
    out = parts[0]
    for p in parts[1:]:
        out = join2(out, p)
        if out is None: return ""
    return out


def denasal(s):
    """Anusvāra before a stop written as the nasal of that stop (śaṃkara -> śaṅkara), as in most name books."""
    for cls, n in (("kKgG", "N"), ("cCjJ", "Y"), ("wWqQ", "R"), ("tTdD", "n"), ("pPbB", "m")):
        s = re.sub("M(?=[" + cls + "])", n, s)
    return s


def norm(s):
    """Spelling-neutral form for comparing (anusvāra = homorganic nasal)."""
    return re.sub(r"[NYRnm](?=[kKgGcCjJwWqQtTdDpPbB])", "M", s)


def _female(st):
    return st[-1:] in ("A", "I", "U") or st.endswith(("SrI", "BU"))


def class_of(final, g):
    out = []
    for name, c in FINALS.items():
        if final in c.get(g, []):
            out.append(name)
    return out


def main():
    lem = json.load(open(os.path.join(ROOT, "work", "indic_lemmas.json"), encoding="utf-8"))
    known = {}
    for i, x in enumerate(lem):
        known.setdefault((norm(x["s"]), x["g"]), i)
    names_any = {norm(x["s"]) for x in lem}
    proper = {norm(x["s"]) for x in lem if set(x["cat"]) & {"person", "being", "epithet"}}
    proper |= {"maDu", "kEwaBa", "kaMsa", "mura", "naraka", "tripura", "mahiza", "rAvaRa", "vftra", "bali",
               "hiraRyakaSipu", "SumBa", "niSumBa", "caRqa", "muRqa", "raktabIja", "andaka", "tAraka", "kAma",
               "pUtanA", "SakawA", "keSin", "arizwa", "bARa", "jalanDara", "gaja", "kAla", "yama", "mftyu", "pura",
               "daSakanWa", "daSAnana", "Kara", "dUzaRa", "tAqakA", "mAyA", "asura", "dEtya", "dAnava", "rAkzasa"}
    female_proper = {norm(x["s"]) for x in lem if x["g"] == "F" and set(x["cat"]) & {"person", "epithet"}
                     and x["s"][-1:] in "AIU"}
    demons = {norm(w) for w in DEMONS}
    for x in lem:
        if any(re.search(r"\b(Asura|Daitya|Dānava|Rākṣasa|demon|Rakṣas)\b", n) for n in x["names"]):
            demons.add(norm(x["s"]))
    female_proper |= {norm(w) for d in ("Pārvatī", "Durgā", "Lakṣmī", "Sītā", "Rādhā", "Sarasvatī", "Gaṅgā", "Devī")
                      for w in DEITY[d]}
    female_proper |= {norm(w) for w in CONCEPTS["earth"][0]}
    female_proper -= {"senA", "prajA", "sanA"}
    concept_of = {}
    for cname, (words, tags) in CONCEPTS.items():
        for w in words:
            concept_of.setdefault(w, cname)
    deity_of = {}
    for d, words in DEITY.items():
        for w in words:
            deity_of.setdefault(w, d)

    out, seen, stats = [], set(), {"rebuilt": 0, "not-rebuilt": 0, "B": 0, "C": 0, "D": 0, "A": 0}
    links = []
    for i, x in enumerate(lem):
        parts, g = x["parts"], x["g"]
        if not parts or len(parts) < 2:
            continue
        if norm(join(parts)) != norm(x["s"]):
            stats["not-rebuilt"] += 1
            continue
        stats["rebuilt"] += 1
        final, left_parts = parts[-1], parts[:-1]
        left = join(left_parts)
        cands = {}            # stem -> rule text

        if left in NOT_A_WORD or len(left) < 2:
            continue
        # 1. final swaps
        finals = [(final, "")]
        okc = set()
        for cname in class_of(final, g):
            c = FINALS[cname]
            w = c.get("when")
            if w == "female-first" and norm(left) not in female_proper: continue
            if w == "being-first" and norm(left) not in demons: continue
            if "from" in c and final not in c["from"]: continue
            if w == "object-first" and left not in HELD: continue
            if cname == "remover" and final in ("Gna", "nASana") and norm(left) in proper: continue
            if cname == "lord" and norm(left) in female_proper and final in FINALS["husband"]["M"]: continue
            okc.add(cname)
            for alt in c[g]:
                if alt != final and (alt, cname) not in finals:
                    finals.append((alt, cname))
        # 2. first-member swaps
        lefts = [(left, "")]
        first = left_parts[0]
        epithet_only = "epithet" in x["cat"] and "list-name" not in x["cat"] and "person" not in x["cat"]
        cn = concept_of.get(first)
        if cn and (cn in ONLY_WITH and not (okc & ONLY_WITH[cn])): cn = None
        if cn and epithet_only and not okc: cn = None
        if cn:
            for w in CONCEPTS[cn][0]:
                if w != first:
                    lefts.append((join([w] + left_parts[1:]), "%s:%s>%s" % (cn, first, w)))
        rel = okc & RELATIONAL
        if rel and left in deity_of:
            d = deity_of[left]
            for w in DEITY[d]:
                if w != left and w not in [l for l, _ in lefts]:
                    lefts.append((w, "%s:%s>%s" % (d, left, w)))
        n_new = 0
        for li, (L, lr) in enumerate(lefts):
            for fi, (F, fr) in enumerate(finals):
                if li == 0 and fi == 0: continue
                st = join2(L, F)
                if st is None: continue
                st = denasal(st)
                key = (norm(st), g)
                rule = " + ".join(r for r in (lr, (fr + ":" + final + ">" + F) if fr else "") if r)
                if key in known:
                    links.append([i, known[key]]); stats["A"] += 1; continue
                if key in seen: continue
                if in_h(st): ev = "B"
                elif attested(nominative(st, g)) or attested(st): ev = "C"
                else: ev = "D"
                cands[st] = (ev, rule, li + fi)
        order = sorted(cands.items(), key=lambda kv: ("BCD".index(kv[1][0]), kv[1][2]))
        for st, (ev, rule, _) in order[:CAP]:
            seen.add((norm(st), g))
            out.append([i, st, g, ev, rule])
            stats[ev] += 1
    json.dump({"forms": out, "links": links}, open(os.path.join(ROOT, "work", "expansions.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    print(stats, len(out), "new forms")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
