"""Index the Cologne Monier-Williams (mw.txt) and Apte (ap90.txt) dictionaries by Devanagari headword.
Builds a JSON cache: {deva_headword: {"mw": [[iast, lex, gloss], ...], "ap": [[iast, lex, gloss], ...]}}"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from sanskrit import slp1_to_deva, deva_to_iast

SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sources", "cologne"))
CACHE = os.path.join(os.path.dirname(__file__), "..", "work", "dict_index.json")


def _slp_markup_to_iast(m):
    return deva_to_iast(slp1_to_deva(m.group(1)))


def _gloss(body, n=200):
    b = body
    b = re.sub(r"<ls[^>]*>.*?</ls>", "", b)
    b = re.sub(r"<info[^>]*/>", "", b)
    b = re.sub(r"<s>(.*?)</s>", lambda m: _slp_markup_to_iast(m), b)
    b = re.sub(r"\{#(.*?)#\}", lambda m: _slp_markup_to_iast(m), b)   # ap90 Sanskrit markup
    b = re.sub(r"<[^>]+>", "", b)
    b = re.sub(r"[{}%¦]|\[Page[^\]]*\]", " ", b)
    b = re.sub(r"\s+", " ", b).strip(" ,;.")
    return b[:n]


def _parse(path, key):
    out = {}
    text = open(path, encoding="utf-8").read()
    for rec in re.finditer(r"<L>[^\n]*?<k1>([^<]+)<k2>([^\n]*)\n(.*?)<LEND>", text, re.S):
        k1, body = rec.group(1), rec.group(3)
        deva = slp1_to_deva(k1)
        lexm = re.search(r"<lex>([^<]+)</lex>", body)
        lex = lexm.group(1) if lexm else ""
        if key == "ap":
            lexm = re.search(r"\b(m|f|n|a)\.\s", body[:200])  # Apte marks gender inline
            lex = lex or (lexm.group(1) + "." if lexm else "")
        gloss = re.sub(r"^¦\s*", "", body.split("¦", 1)[-1]) if "¦" in body else body
        out.setdefault(deva, []).append([deva_to_iast(deva), lex, _gloss(gloss)])
    return out


def load():
    if os.path.exists(CACHE):
        return json.load(open(CACHE, encoding="utf-8"))
    mw = _parse(os.path.join(SRC, "mw.txt"), "mw")
    ap = _parse(os.path.join(SRC, "ap90.txt"), "ap")
    idx = {}
    for k, v in mw.items(): idx.setdefault(k, {})["mw"] = v[:15]
    for k, v in ap.items(): idx.setdefault(k, {})["ap"] = v[:4]
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(idx, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    return idx


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    idx = load()
    print(len(idx), "headwords")
    for w in sys.argv[1:]:
        print(w, json.dumps(idx.get(w), ensure_ascii=False)[:600])
