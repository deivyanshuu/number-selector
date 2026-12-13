"""Build the creative-name corpus (handles, channel names, pen and stage names, business names)
and the pattern summary the studio's creative finder uses.

Sources (all public; raw copies in Divine Names/sources/creative/, git-ignored):
  wikidata/  SPARQL results from query.wikidata.org (CC0):
             ig.tsv  Instagram username (P2003)      yt.tsv  YouTube handle (P11245)
             tt.tsv  TikTok username (P7085)         tw.tsv  Twitch channel (P5797)
             ps.tsv  pseudonym = pen / stage name (P742)
             occ.tsv occupation (P106), inst.tsv instance of (P31), ctry.tsv country (P27|P17|P495),
             fol.tsv social media followers (P8687, max), lab_*.tsv English labels,
             qlab*.tsv labels of occupations / classes, iso.tsv country ISO codes
  github/    public copies of ranked lists: Social Blade top 5000 YouTube, Global YouTube Statistics 2023,
             top 1000 subscribed, Channelcrawler 1000, UK top 100, Instagram top 200, Twitch top 1000,
             TikTok top 100, Crunchbase companies (2014 open export), Y Combinator companies 2024,
             Indian startup funding list.

Only the public name or handle, a purpose group, a country code and a size signal are kept.
The real names behind pen names, stage names and personal accounts are used only to work out the
naming style (own name, initials, alias ...) and are NOT written out.

Outputs:
  data/creative-corpus.tsv.gz   name, platform, group, country, size, style, affix, words
  data/creative-patterns.json   per purpose: styles and their shares, prefixes, suffixes, separators,
                                lengths, word banks, Indian subset, pen and stage name forms
Run:  python -I "Divine Names/scripts/build_creative_corpus.py"   (needs: wordfreq)
"""
import collections, csv, gzip, json, math, os, re, sys, unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "Divine Names", "sources", "creative")
WD, GH = os.path.join(SRC, "wikidata"), os.path.join(SRC, "github")
OUT_CORPUS = os.path.join(ROOT, "data", "creative-corpus.tsv.gz")
OUT_PAT = os.path.join(ROOT, "data", "creative-patterns.json")
csv.field_size_limit(10 ** 8)

from wordfreq import zipf_frequency

def fold(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c))

def qid(x):
    m = re.search(r"(Q\d+)>?$", x.strip())
    return m.group(1) if m else ""

def val(x):
    x = x.strip()
    m = re.match(r'^"(.*)"(?:@[\w-]+|\^\^<[^>]+>)?$', x)
    return m.group(1) if m else x

def read_tsv(name):
    path = os.path.join(WD, name)
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8", errors="replace") as f:
        next(f, None)
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 2 or not p[0].startswith("<http://www.wikidata.org/entity/"):
                continue   # a query that ran out of time ends in a Java stack trace: skip it
            yield qid(p[0]), val(p[1])

# ---------- purpose groups from occupations and kinds of item
GROUP_RULES = [
    ("adult", r"pornograph|\bav idol|erotic|gravure|adult|escort|stripper|camgirl|onlyfans"),
    ("gamer", r"gamer|e-?sports|twitch|online streamer|speedrunner|vtuber|streamer"),
    ("creator", r"youtuber|youtube|influencer|vlogger|blogger|podcast|content creator|internet celebrity|tiktok|internet personality|social media|instagram"),
    ("music", r"singer|musician|rapper|composer|songwriter|record producer|guitarist|disc jockey|\bdj\b|recording artist|pianist|lyricist|drummer|bassist|violinist|conductor|music|vocalist|beatbox|band\b|girl group|boy band|musical|record label|orchestra|choir|idol group"),
    ("screen", r"actor|actress|comedian|dancer|presenter|television|tarento|announcer|radio personality|model|magician|choreograph|film director|director|filmmaker|seiy|idol|entertainer|drag|performer|circus|clown|reality|beauty pageant|stunt|cinematograph|film producer|producer"),
    ("writer", r"writer|novelist|poet|journalist|author|playwright|screenwriter|translator|essayist|columnist|critic|lyricist|librettist|editor|cartoonist|comics|manga|publisher|scholar|historian|philosopher"),
    ("art", r"painter|artist|illustrator|photographer|sculptor|designer|architect|calligraph|tattoo|animator|craft"),
    ("sport", r"player|athlete|wrestler|boxer|fighter|cyclist|swimmer|judoka|gymnast|skater|runner|racing|driver|coach|tennis|golfer|skier|cricket|football|club|team|olympic|chess"),
    ("business", r"business|enterprise|company|brand|restaurant|hotel|shop|store|retail|chain|startup|manufacturer|bank|airline|brewery|winery|cafe|bakery|software|app\b|website|agency|studio|label|publisher|trademark|product|service|food|fashion|cosmetic|clothing|supermarket|entrepreneur|businessperson|investor|executive|chef"),
]
GROUP_RE = [(g, re.compile(r, re.I)) for g, r in GROUP_RULES]

def group_of(labels):
    """the first rule that any of the item's occupation or class labels match; adult content is dropped"""
    hit = {}
    for l in labels:
        for i, (g, rx) in enumerate(GROUP_RE):
            if rx.search(l):
                hit[g] = min(hit.get(g, 99), i)
    if not hit:
        return "other"
    if "adult" in hit:
        return "adult"
    return min(hit, key=lambda g: hit[g])

POLITICS = re.compile(r"politician|diplomat|military|officer|judge|jurist|lawyer|priest|bishop|monarch|noble|civil servant|government|political party|embassy|municipality|commune|city|village|parish", re.I)

# ---------- word splitting: a handle like "tastykitchenvlogs" -> tasty kitchen vlogs
_WCACHE = {}
def wscore(w):
    if w not in _WCACHE:
        z = zipf_frequency(w, "en") if len(w) > 1 else (3.0 if w in ("a", "i") else 0)
        _WCACHE[w] = z
    return _WCACHE[w]

SHORT_OK = {"of", "to", "in", "on", "my", "me", "go", "tv", "up", "by", "at", "it", "is", "no", "so", "we", "us", "hi", "ok", "mr", "dr", "dj", "mc", "yo", "oh", "ai", "uk", "an", "be", "do", "he"}
def is_word(w):
    z = wscore(w)
    n = len(w)
    return (n >= 5 and z >= 2.3) or (n == 4 and z >= 2.8) or (n == 3 and z >= 4.0) or (n == 2 and w in SHORT_OK)

def wval(w):
    n, z = len(w), wscore(w)
    return (n - 3.5 if n >= 4 else -1.0) + 0.3 * (z - 3)

def segment(s):
    """best split of a lowercase letter string into known words (tasty kitchen vlogs); a run of unknown letters
    is one coined chunk (carry + minati)"""
    n = len(s)
    best = [(0.0, [], True)] + [(-1e9, [], True)] * n
    for i in range(1, n + 1):
        for j in range(max(0, i - 20), i):
            w = s[j:i]
            if is_word(w):
                sc, parts = best[j][0] + wval(w), best[j][1] + [(w, True)]
            elif best[j][2]:   # an unknown chunk may not follow another unknown chunk
                sc, parts = best[j][0] - 1.5, best[j][1] + [(w, False)]
            else:
                continue
            if sc > best[i][0]:
                best[i] = (sc, parts, is_word(w))
    return best[n][1]

# ---------- naming style of a handle, worked out against the account's own (real) name
AFFIX_PRE = ["official", "the", "its", "it's", "im", "iam", "real", "therealthe", "thereal", "mr", "mrs", "miss", "ms", "dr", "dj", "mc", "lil", "big",
             "team", "hey", "hi", "just", "simply", "being", "yourboy", "ur", "mister", "sir", "king", "queen", "chef", "coach", "guru", "baba", "bhai", "didi", "uncle", "aunty", "captain", "prof", "x", "i", "my", "by"]
AFFIX_SUF = ["official", "officiel", "oficial", "offical", "tv", "music", "musique", "musica", "films", "film", "movies", "studio", "studios", "art", "arts", "artist", "art", "show", "live",
             "vlogs", "vlog", "vlogger", "gaming", "games", "plays", "comedy", "fitness", "fit", "beauty", "style", "makeup", "kitchen", "cooks", "food", "travels", "travel",
             "photography", "photo", "photos", "designs", "design", "books", "writes", "writer", "author", "poet", "poetry", "india", "hq", "world", "channel", "media", "productions",
             "official", "real", "the", "x", "xo", "x0", "yt", "ttv", "tiktok", "insta", "ig", "page", "fan", "fanpage", "fc", "team", "family", "fam", "crew", "squad", "academy",
             "classes", "tutorials", "tech", "talks", "talk", "podcast", "pod", "news", "daily", "life", "lifestyle", "diaries", "tales", "stories", "creations", "dance", "dancer",
             "sings", "singer", "beats", "records", "rapper", "dj", "band", "actor", "actress", "model", "fashion", "boutique", "store", "shop", "co", "inc", "ltd", "group", "now", "here",
             "online", "global", "hindi", "desi", "bhai", "ji", "wala", "wali", "ki", "ka", "the1st", "only", "himself", "herself", "is", "uk", "us", "usa", "in", "fr", "br", "jp", "kr"]
AFF_PRE_SET, AFF_SUF_SET = set(AFFIX_PRE), set(AFFIX_SUF)

def tokens(label):
    t = re.findall(r"[a-z]+", fold(label).lower())
    return [x for x in t if x not in ("jr", "sr", "ii", "iii", "the", "of", "and", "de", "da", "van", "von", "la", "le", "el", "al", "bin", "ibn", "mc")] or t

def split_affix(rest, where):
    """is `rest` an affix (official, tv, digits, an underscore...)? returns its kind or None"""
    r = re.sub(r"[_.\-]", "", rest)
    if r == "":
        return "sep"
    if r.isdigit():
        return "digits"
    if where == "pre" and r in AFF_PRE_SET:
        return r
    if where == "suf" and r in AFF_SUF_SET:
        return r
    if where == "suf" and re.fullmatch(r"[a-z]+\d+", r) and r.rstrip("0123456789") in AFF_SUF_SET:
        return r.rstrip("0123456789") + "+digits"
    return None

def style_of(handle, label, human):
    """naming style: name, name+affix, first, first+affix, last, initials, name+word, words, word+coined, coined"""
    h = fold(handle).lower()
    letters = re.sub(r"[^a-z0-9]", "", h)
    core = re.sub(r"[^a-z]", "", h)
    toks = tokens(label) if label else []
    full = "".join(toks)
    out = {"affix": ""}
    if toks and len(full) >= 3:
        cand = [("name", full)]
        if len(toks) >= 2:
            cand += [("name", toks[0] + toks[-1]), ("name", toks[-1] + toks[0])]
            cand += [("first", toks[0]), ("last", toks[-1])]
            ini = "".join(t[0] for t in toks)
            cand += [("initials", ini), ("initials", ini[:-1] + toks[-1]), ("initials", toks[0] + ini[1:])]
        for st, base in cand:
            if len(base) < 2 or (st in ("first", "last") and len(base) < 3):
                continue
            if letters == base or core == base:
                return st if st != "name" or human else "brand", ""
            if h.startswith(base) or letters.startswith(base):
                rest = (h if h.startswith(base) else letters)[len(base):]
                a = split_affix(rest, "suf")
                if a:
                    return (st if st != "name" or human else "brand") + "+affix", ("suf:" + a)
            idx = h.find(base)
            if idx > 0:
                pre, rest = h[:idx], h[idx + len(base):]
                a = split_affix(pre, "pre")
                b = split_affix(rest, "suf") if rest else "sep"
                if a and b:
                    return (st if st != "name" or human else "brand") + "+affix", ("pre:" + a) + ("" if b == "sep" else "|suf:" + b)
        # a part of the own name with other words: name+word (CarryMinati, SnehaCooks)
        for t in sorted(toks, key=len, reverse=True):
            if len(t) >= 3 and t in core:
                other = core.replace(t, " ", 1).strip()
                if other:
                    return ("name+word" if human else "brand+word"), "word:" + other.replace(" ", "")
    # nothing of the own name: an alias made of words, a word and a coined part, or a coined word
    if not core:
        return "digits", ""
    seg = segment(core)
    known = [w for w, ok in seg if ok]
    unknown = [w for w, ok in seg if not ok]
    if not unknown:
        return ("word" if len(known) == 1 else "words"), ""
    if known and sum(len(w) for w in known) >= len(core) * 0.5:
        return "word+coined", ""
    return "coined", ""

SIZE_BUCKETS = [(1e8, "100M+"), (1e7, "10M+"), (1e6, "1M+"), (1e5, "100k+"), (1e4, "10k+"), (0, "")]
def bucket(n):
    try:
        n = float(n)
    except (TypeError, ValueError):
        return ""
    for lim, b in SIZE_BUCKETS:
        if n >= lim and lim:
            return b
    return ""

def num(s):
    s = str(s or "").strip().replace(",", "").lower()
    m = re.match(r"^([\d.]+)\s*([kmb]?)", s)
    if not m:
        return 0
    try:
        v = float(m.group(1))
    except ValueError:
        return 0
    return v * {"": 1, "k": 1e3, "m": 1e6, "b": 1e9}[m.group(2)]

# ---------- read everything
def main():
    qlab = {}
    for f in ("qlab.tsv", "qlab2.tsv"):
        for q, l in read_tsv(f) or []:
            qlab[q] = l
    iso = {q: v for q, v in (read_tsv("iso.tsv") or [])}
    labels = {}
    for f in sorted(os.listdir(WD)):
        if f.startswith("lab"):
            for q, l in read_tsv(f):
                labels.setdefault(q, l)
    occ, inst, ctry, fol = collections.defaultdict(set), collections.defaultdict(set), {}, {}
    for q, o in read_tsv("occ.tsv"):
        occ[q].add(qlab.get(qid(o) or o, ""))
    for q, o in read_tsv("inst.tsv"):
        inst[q].add(qlab.get(qid(o) or o, ""))
    for q, c in read_tsv("ctry.tsv"):
        c2 = iso.get(qid(c) or c)
        if c2 and q not in ctry:
            ctry[q] = c2
    for q, n in read_tsv("fol.tsv"):
        try:
            fol[q] = float(n)
        except ValueError:
            pass

    rows = []   # name, platform, group, country, size, style, affix, words
    seen = set()
    stats = collections.Counter()
    skipped = collections.Counter()

    def add(name, platform, group, country, size, style, affix):
        name = name.strip()
        if not name or len(name) > 40:
            return
        k = (name.lower(), platform)
        if k in seen:
            return
        seen.add(k)
        core = re.sub(r"[^a-z]", "", fold(name).lower())
        words = " ".join(w for w, ok in segment(core) if ok) if core and len(core) <= 30 else ""
        rows.append([name, platform, group, country, size, style, affix, words])
        stats[platform] += 1

    for fname, platform in (("ig.tsv", "instagram"), ("yt.tsv", "youtube"), ("tt.tsv", "tiktok"), ("tw.tsv", "twitch")):
        for q, h in read_tsv(fname):
            h = h.lstrip("@").strip()
            human = "human" in inst.get(q, ())
            ls = occ.get(q, set()) | inst.get(q, set())
            if any(POLITICS.search(l) for l in ls) and not any(GROUP_RE[i][1].search(l) for l in ls for i in range(1, 6)):
                skipped["politics/government"] += 1
                continue
            g = group_of(ls)
            if g == "adult":
                skipped["adult"] += 1
                continue
            if platform == "twitch" and g in ("other", "creator"):
                g = "gamer"
            lab = labels.get(q, "")
            st, af = style_of(h, lab, human) if (lab or not human) else ("?", "")
            add(h, platform, g, ctry.get(q, ""), bucket(fol.get(q)), st, af)

    # pen names and stage names: the alias itself is the name. Its style is worked out against the real name.
    TITLES = re.compile(r"^(dr|mr|mrs|miss|ms|sir|lady|lord|king|queen|prince|princess|aunt|auntie|uncle|cousin|grandma|grandpa|mother|father|brother|sister|captain|professor|prof|mc|dj|lil|big|young|baba|guru|pandit|ustad|maulana|swami|sant|kavi|bhai|didi|the)\b\.?", re.I)
    for q, alias in read_tsv("ps.tsv"):
        human = "human" in inst.get(q, ())
        ls = occ.get(q, set())
        g = group_of(ls)
        if g == "adult" or not human:
            if g == "adult":
                skipped["adult"] += 1
            continue
        if any(POLITICS.search(l) for l in ls) and g == "other":
            skipped["politics/government"] += 1
            continue
        a = fold(alias).strip()
        if not re.search(r"[A-Za-z]", a) or len(a) > 40:
            continue
        real = tokens(labels.get(q, ""))
        at = tokens(a)
        parts = a.replace(".", ". ").split()
        if TITLES.match(a):
            st = "title+name"
        elif len(parts) >= 2 and all(re.fullmatch(r"[A-Za-z]\.?", p) for p in parts[:-1]) and len(parts[-1]) > 2:
            st = "initials+surname"
        elif len(parts) == 1:
            st = "one word"
        elif re.search(r"\d", a):
            st = "with number"
        else:
            st = "two words" if len(parts) == 2 else "three+ words"
        keep = ""
        if real and at:
            if at[0] == real[0] and len(at) > 1:
                keep = "keeps first name"
            elif at[-1] == real[-1] and len(at) > 1 and at[0] != real[0]:
                keep = "keeps surname"
            elif any(t in real for t in at):
                keep = "keeps part"
            elif any(t[:3] == r[:3] for t in at for r in real if len(t) >= 3 and len(r) >= 3):
                keep = "same opening"
            else:
                keep = "all new"
        platform = "pen" if g == "writer" else "stage" if g in ("music", "screen", "sport", "creator", "gamer", "art") else "alias"
        add(a, platform, g, ctry.get(q, ""), bucket(fol.get(q)), st, keep)

    # ranked lists from GitHub copies
    def gh(fname):
        p = os.path.join(GH, fname)
        if not os.path.exists(p):
            return []
        with open(p, encoding="utf-8-sig", errors="replace") as f:
            sample = f.read(4096); f.seek(0)
            dl = ";" if sample.count(";") > sample.count(",") else ","
            return list(csv.DictReader(f, delimiter=dl))
    def ytrow(name, cat, country, subs, src):
        name = re.sub(r"\s+@UC[\w-]+$", "", (name or "").split("|")[0]).strip()
        if not name or "?" in name:
            return
        g = "gamer" if re.search(r"gam", cat or "", re.I) else "music" if re.search(r"music", cat or "", re.I) else "creator"
        st, af = style_of(name, "", False)
        add(name, "youtube-list", g, country or "", bucket(subs), st, af)
    for r in gh("socialblade_top5000.csv"):
        ytrow(r.get("Channel name"), "", "", num(r.get("Subscribers")), "sb")
    for r in gh("global_youtube_2023.csv"):
        ytrow(r.get("Youtuber"), r.get("category"), r.get("Abbreviation"), num(r.get("subscribers")), "gys")
    for r in gh("top_subscribed_1000.csv"):
        ytrow(r.get("Youtube Channel"), r.get("Category"), "", num(r.get("Subscribers")), "ts")
    for r in gh("channelcrawler_1000.csv"):
        ytrow(r.get("username"), r.get("category"), "", num(r.get("subscribers")), "cc")
    for r in gh("uk_youtube_100.csv"):
        ytrow(r.get("NOMBRE"), "", "GB", num(r.get("SEGUIDORES")), "uk")
    for r in gh("instagram_top200.csv"):
        h = (r.get("channel_info") or "").strip()
        st, af = style_of(h, "", False)
        add(h, "instagram-list", "creator", "", bucket(num(r.get("followers"))), st, af)
    for r in gh("twitch_top1000.csv"):
        h = (r.get("Channel") or "").strip()
        st, af = style_of(h, "", False)
        add(h, "twitch-list", "gamer", "", bucket(num(r.get("Followers"))), st, af)
    for r in gh("tiktok_top100.csv"):
        h = (r.get("Username") or "").strip()
        st, af = style_of(h, "", False)
        add(h, "tiktok-list", "creator", "", bucket(num(r.get("Followers"))), st, af)

    # businesses: the name only, with the field of work
    def biz(name, cat, country, size):
        name = (name or "").strip().strip("#:.-_ ")
        if not name or len(name) > 30 or not re.search(r"[A-Za-z]", name):
            return
        st, af = style_of(name, "", False)
        add(name, "business", "business:" + (cat or "").split("|")[0].strip()[:40], country, size, st, af)
    for r in gh("crunchbase_companies.csv"):
        cc = {"IND": "IN", "USA": "US", "GBR": "GB", "CAN": "CA"}.get(r.get("country_code") or "", (r.get("country_code") or "")[:2])
        biz(r.get("name"), r.get("category_list"), cc, bucket(num(r.get("funding_total_usd"))))
    yind = collections.defaultdict(list)
    for r in gh("ycombinator_industries.csv"):
        yind[r.get("id")].append(r.get("industry") or "")
    for r in gh("ycombinator_companies.csv"):
        biz(r.get("name"), (yind.get(r.get("id")) or [""])[-1], "", "")
    for r in gh("indian_startups.csv"):
        biz(r.get("Startup Name"), r.get("Industry Vertical"), "IN", "")

    rows.sort(key=lambda r: (r[1], r[2], r[0].lower()))
    with gzip.open(OUT_CORPUS, "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["name", "platform", "group", "country", "size", "style", "affix", "words"])
        w.writerows(rows)
    print("rows", len(rows), dict(stats), "skipped", dict(skipped))
    summarize(rows)

# ---------- the summary the app reads
PURPOSE_OF = {
    "youtube": lambda r: r[1] in ("youtube", "youtube-list"),
    "instagram": lambda r: r[1] in ("instagram", "instagram-list", "tiktok", "tiktok-list"),
    "gamer": lambda r: r[1] in ("twitch", "twitch-list") or (r[2] == "gamer" and r[1] in ("youtube", "youtube-list", "instagram")),
    "stage": lambda r: r[1] == "stage",
    "pen": lambda r: r[1] == "pen",
    "business": lambda r: r[1] == "business" or (r[2] == "business" and r[1] == "instagram"),
}

def summarize(rows):
    out = {"built": "2026-12-14", "total": len(rows), "purposes": {}, "note":
           "Shares are of real public accounts and names (Wikidata, Social Blade and other public top lists, Crunchbase, Y Combinator). Only styles, affixes and words are kept here; the full list is data/creative-corpus.tsv.gz."}
    by_platform = collections.Counter(r[1] for r in rows)
    out["by_platform"] = dict(by_platform)
    for p, test in PURPOSE_OF.items():
        sub = [r for r in rows if test(r)]
        out["purposes"][p] = block(sub, p)
        ind = [r for r in sub if r[3] in ("IN", "PK", "BD", "NP", "LK")]
        if len(ind) >= 40:
            out["purposes"][p]["india"] = block(ind, p, small=True)
    # per group inside Instagram/YouTube: musicians, actors, creators, writers ... use different styles
    out["groups"] = {}
    for g in ("music", "screen", "creator", "gamer", "writer", "art", "sport", "business"):
        sub = [r for r in rows if r[2] == g and r[1] in ("instagram", "youtube", "tiktok")]
        if len(sub) >= 100:
            out["groups"][g] = block(sub, g, small=True)
    # business fields: the words used per field
    fields = collections.defaultdict(list)
    for r in rows:
        if r[1] == "business" and r[2].startswith("business:"):
            fields[r[2][9:].lower()].append(r)
    out["business_fields"] = {f: {"n": len(v), "styles": shares(v, 5), "words": topwords(v, 40), "endings": endings(v, 20)} for f, v in sorted(fields.items(), key=lambda x: -len(x[1]))[:120] if len(v) >= 30}
    with open(OUT_PAT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print("patterns", os.path.getsize(OUT_PAT), "bytes")
    for p, b in out["purposes"].items():
        print(p, b["n"], b["styles"][:8])

def shares(sub, k=12):
    c = collections.Counter(r[5] for r in sub if r[5] != "?")
    n = sum(c.values()) or 1
    return [[s, round(v / n, 4)] for s, v in c.most_common(k)]

def topwords(sub, k):
    c = collections.Counter()
    for r in sub:
        for w in set(r[7].split()):
            if len(w) >= 3 and wscore(w) >= 2.5:
                c[w] += 1
    return [[w, v] for w, v in c.most_common(k)]

def endings(sub, k):
    c = collections.Counter()
    for r in sub:
        core = re.sub(r"[^a-z]", "", fold(r[0]).lower())
        seg = segment(core)
        if len(seg) >= 2 and seg[-1][1] and len(seg[-1][0]) >= 2:
            c[seg[-1][0]] += 1
        m = re.search(r"(ify|ly|io|oo|ix|ex|ex|ya|ra|ka|a|o|i|us|um|on|er|hub|lab|labs|ai|x|go|kart|mart|wala|ji|tech|soft|ware|works|base|box|bay|ville|land|nation|verse|sphere|matic|ster|ist)$", core)
        if m:
            c["-" + m.group(1)] += 1
    return [[w, v] for w, v in c.most_common(k)]

def block(sub, p, small=False):
    b = {"n": len(sub), "styles": shares(sub)}
    pre, suf = collections.Counter(), collections.Counter()
    for r in sub:
        for part in r[6].split("|"):
            if part.startswith("pre:"):
                pre[part[4:]] += 1
            elif part.startswith("suf:"):
                suf[part[4:]] += 1
    n = len(sub) or 1
    b["prefixes"] = [[a, round(v / n, 4)] for a, v in pre.most_common(20)]
    b["suffixes"] = [[a, round(v / n, 4)] for a, v in suf.most_common(30)]
    names = [r[0] for r in sub]
    b["seps"] = {"underscore": round(sum("_" in x for x in names) / n, 4), "dot": round(sum("." in x for x in names) / n, 4),
                 "digits": round(sum(bool(re.search(r"\d", x)) for x in names) / n, 4), "space": round(sum(" " in x for x in names) / n, 4),
                 "camel": round(sum(bool(re.search(r"[a-z][A-Z]", x)) for x in names) / n, 4)}
    L = sorted(len(re.sub(r"[^A-Za-z0-9]", "", x)) for x in names) or [0]
    b["len"] = {"p25": L[len(L) // 4], "med": L[len(L) // 2], "p75": L[3 * len(L) // 4]}
    if p in ("pen", "stage"):
        k = collections.Counter(r[6] for r in sub if r[6])
        b["keeps"] = [[a, round(v / n, 4)] for a, v in k.most_common(6)]
    b["words"] = topwords(sub, 60 if not small else 30)
    return b

if __name__ == "__main__":
    main()
