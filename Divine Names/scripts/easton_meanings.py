"""Meanings of Bible names from Easton's Bible Dictionary (1897), which opens most name entries with the
meaning of the Hebrew name: 'Abdeel. Servant of God, ...', 'Abel. (Heb. Hebhel), a breath, or vanity, the
second son of ...', 'Abez. Tin, or white, a town in ...'. Only that opening gloss is taken, and only when it
looks like a gloss (short, no person or place description).

Output: work/easton_meanings.json {lowercase name: meaning}
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")

NOT_GLOSS = re.compile(r"^(the|a|an|one|son|sons|daughter|wife|mother|father|king|queen|chief|grandson|brother|sister|"
                       r"called|also|see|same|probably|perhaps|name|in|of|this|his|her|it|was|is|from|a\s|son of|"
                       r"town|city|place|mountain|river|valley|district|levite|priest|prophet|descendant|head|"
                       r"captain|governor|ancestor|chap|ch\.|comp|heb|gr\.|r\.v|a\.v|chr|neh|ezra|gen|ex|num|deut|josh|judg|sam|kings)\b",
                       re.I)


def gloss(text):
    t = re.sub(r"\[[^\]]*\]\([^)]*\)", "", text or "").strip()
    t = re.sub(r"^\((?:Heb|Gr|Chald|Aram|Assyr)\.[^)]*\),?\s*", "", t)
    t = re.sub(r"^=\s*", "", t)
    if not t: return ""
    # the gloss runs to the first full stop, or to the comma that starts the description
    m = re.match(r"([^.;()\[]{2,60}?)(?:\.|;|\(|,\s+(?:a|an|the|one|son|daughter|wife|king|chief|probably|called|also|"
                 r"in|of|who|which|was|is|grandson|brother|father|mother|town|city|place)\b|$)", t)
    if not m: return ""
    g = m.group(1).strip().strip(",: ")
    if not g or NOT_GLOSS.match(g): return ""
    if len(g.split()) > 8: return ""
    if re.match(r"(used|another|which|that|“|\"|‘)", g, re.I) or re.search(r"\b(of|or|and|the|a|to|by|with)$", g): return ""
    # a gloss names no people or places other than God
    caps = [w for w in re.findall(r"\b[A-Z][a-z]+", g)[1:] if w not in ("God", "Jehovah", "Lord", "Jah", "Baal", "Jah's")]
    if caps: return ""
    return g[:1].lower() + g[1:] if not re.match(r"(God|Jehovah|Lord)\b", g) else g


def main():
    E = json.load(open(os.path.join(ROOT, "sources", "bible", "easton.json"), encoding="utf-8"))
    out = {}
    for r in sorted(E, key=lambda r: r["fields"].get("index", 0)):
        f = r["fields"]
        k = (f.get("termLabel") or "").strip().lower()
        if not k or k in out or not re.fullmatch(r"[a-z\-']+", k): continue
        g = gloss(f.get("dictText"))
        if g: out[k] = g
    json.dump(out, open(os.path.join(ROOT, "work", "easton_meanings.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(len(out), "Bible names with a meaning")
    for k in list(out)[:400:10]: print(" ", k, "=", out[k])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
