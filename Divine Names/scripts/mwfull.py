"""Full reader for the Cologne Monier-Williams (mw.txt) and Apte (ap90.txt) dictionaries.

load() returns {slp1_headword: [sense, ...]} where a sense is a dict:
  parts : the compound split MW gives in k2 (list of SLP1 members, e.g. ["nAga", "rAja"])
  e     : MW's entry level code (1, 1A, 3, 3A ...)
  lex   : gender / word class, inherited from the head sense when MW writes lex="inh"
  g     : the English gloss with Sanskrit in IAST, literature references removed
  refs  : proper names MW marks with <s1> (people, gods, places) in this sense
  lit   : literature references (MBh., R., Pur., RV., L. ...); "L." alone = only in lexicons
  name  : True when the sense is a proper name ("N. of ...", "ep. of ...", or a following "of ..." sense)
Cached in work/mw_full.pkl.
"""
import os, pickle, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from sanskrit import slp1_to_deva, deva_to_iast

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "sources", "cologne")
CACHE = os.path.join(HERE, "..", "work", "mw_full.pkl")
AP_CACHE = os.path.join(HERE, "..", "work", "ap_full.pkl")


def slp_iast(s):
    return deva_to_iast(slp1_to_deva(s))


def clean_gloss(b):
    b = re.sub(r"<ls[^>]*>.*?</ls>", "", b)
    b = re.sub(r"<info[^>]*/>", "", b)
    b = re.sub(r"<srs/>", "", b)
    b = re.sub(r"<s>(.*?)</s>", lambda m: slp_iast(m.group(1).replace("/", "").replace("^", "").replace("\\", "")), b)
    b = re.sub(r'<s1[^>]*>(.*?)</s1>', r"\1", b)
    b = re.sub(r"<[^>]+>", "", b)
    b = re.sub(r"\[Page[^\]]*\]|¦", " ", b)
    b = re.sub(r"\s+", " ", b).strip(" ,;")
    b = re.sub(r"\(\s*\)", "", b)
    b = re.sub(r"\s+([,;.])", r"\1", b)
    return b.strip(" ,;")


def parse_mw():
    text = open(os.path.join(SRC, "mw.txt"), encoding="utf-8").read()
    out = {}
    head_lex = {}
    last_was_name = {}
    for rec in re.finditer(r"<L>[^\n]*?<k1>([^<]+)<k2>([^<\n]*)(?:<e>([^\n<]*))?[^\n]*\n(.*?)<LEND>", text, re.S):
        k1, k2, e, body = rec.group(1), rec.group(2), (rec.group(3) or "").strip(), rec.group(4)
        parts = [p for p in re.sub(r"[/^\\]", "", k2).split("—") if p]
        info = re.search(r'<info lex="([^"]*)"', body)
        lexm = re.search(r"<lex>(.*?)</lex>", body)
        lex = re.sub(r"<[^>]+>", "", lexm.group(1)) if lexm else ""
        lexkey = (k1, e.rstrip("ABCDEFGHIJ"))
        if info and info.group(1) == "inh":
            lex = head_lex.get(lexkey, lex)
        elif lex:
            head_lex[lexkey] = lex
        g_body = body.split("¦", 1)[1] if "¦" in body else body
        refs = [re.sub(r"<[^>]+>", "", r) for r in re.findall(r"<s1[^>]*>(.*?)</s1>", g_body)]
        refs += [m for m in re.findall(r'<s1 n="([^"]+)"', g_body)]
        lit = re.findall(r"<ls[^>]*>([^<]*)</ls>", g_body)
        g = clean_gloss(g_body)
        gl = g.lstrip()
        is_name = bool(re.match(r"(?:(?:m|f|n|mfn|mf|du|pl)\.\s*)*(?:\(\S+\)\s*)?(?:N\.|ep\.|pl\. N\.)\s*of\b", gl)) \
            or bool(re.search(r"(?:^|[;,] )(?:N\.|ep\.) of\b", gl[:60]))
        if not is_name and last_was_name.get(lexkey) and re.match(r"of\s", gl):
            is_name = True            # MW continues a list of names with "¦ of a king ..."
        last_was_name[lexkey] = is_name
        out.setdefault(k1, []).append({"parts": parts, "e": e, "lex": lex, "g": g, "refs": refs,
                                       "lit": [l.strip() for l in lit], "name": is_name})
    return out


def parse_ap():
    text = open(os.path.join(SRC, "ap90.txt"), encoding="utf-8").read()
    out = {}
    for rec in re.finditer(r"<L>[^\n]*?<k1>([^<]+)<k2>([^\n]*)\n(.*?)<LEND>", text, re.S):
        k1, body = rec.group(1), rec.group(3)
        b = re.sub(r"\{#(.*?)#\}", lambda m: slp_iast(m.group(1)), body)
        b = re.sub(r"\{@(.*?)@\}", r"\1", b)
        b = re.sub(r"\{%(.*?)%\}", r"\1", b)
        b = re.sub(r"<[^>]+>|\[Page[^\]]*\]|¦", " ", b)
        b = re.sub(r"\s+", " ", b).strip()
        out.setdefault(k1, []).append(b)
    return out


def load():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, "rb"))
    d = parse_mw()
    pickle.dump(d, open(CACHE, "wb"), protocol=pickle.HIGHEST_PROTOCOL)
    return d


def load_ap():
    if os.path.exists(AP_CACHE):
        return pickle.load(open(AP_CACHE, "rb"))
    d = parse_ap()
    pickle.dump(d, open(AP_CACHE, "wb"), protocol=pickle.HIGHEST_PROTOCOL)
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    d = load(); a = load_ap()
    print(len(d), "MW headwords;", sum(len(v) for v in d.values()), "senses;", len(a), "Apte headwords")
    print(sum(1 for v in d.values() if any(s["name"] for s in v)), "MW headwords with a proper-name sense")
    for w in sys.argv[1:]:
        for s in d.get(w, []):
            print(w, s["e"], s["parts"], s["lex"], "|", s["g"][:160], "| refs", s["refs"][:4], "| name" if s["name"] else "", s["lit"][:4])
