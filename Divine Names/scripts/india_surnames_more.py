"""More Indian surnames: every surname found at least 300 times, added to data/surnames.json.

data/surnames.json (built by india_surnames.py from the full instate table) keeps surnames found 1,500 times or
more. The full table is on Hugging Face (gojiberries/instate), which answers "Invalid username or password" to a
download without an account, and its Dataverse copy is restricted. The open file used here is
lastname_langs_india.tab from the same Dataverse dataset (doi:10.7910/DVN/ZXMVTJ, CC0): for each surname string,
how many people with it speak each language. It covers about a third of the rolls, so a surname found 300 times
in it is found at least 300 times in all of India; its count is kept as "at least" (fifth field "p").

Cleaning follows india_surnames.py where it can without the per-state shares:
- spellings said the same (Thakur / Thaakoor) are one surname; one already in surnames.json is not added again
- the shown spelling is the commonest one that does not look machine-made (no aa/ee/oo at the end, no m before
  k or g), and a surname with only machine-made spellings is left out
- titles and words that are not surnames (Devi, Kumari, Begam, Md) are left out
- a first name standing in the surname place is left out when it is used as a first name in India at least 0.45
  times as often as this partial count (0.15 of the full count, as in india_surnames.py)
- a personal name from the name directory used mostly by Tamil, Telugu, Kannada or Malayalam speakers (a father's
  name in the South) is left out, as is any surname used mostly by Tamil speakers
- a spelling with the same consonants in the same order and as many vowel sounds as a surname already in the
  list is that surname written another way (Mondol / Mondal, Bishwis / Biswas, Sinh / Singh) and is not added;
  among the new ones, such a spelling goes into the commonest one when that is twice as common
- an opening pair of consonants not used in Indian names (Sbai) or an ending like nv (Uranv) is a machine slip
- no regions: the language shares in this file are estimated, so a region filter in the app keeps to the
  surnames found 1,500 times or more

Input:  sources/india_surnames/lastname_langs_india.csv  (git-ignored; the .tab file saved as CSV)
        ../data/surnames.json, ../data/names-more.json, ../data/directory.json
Output: ../data/surnames.json and ../data/surnames.js, the new surnames after the old ones, most used first
"""
import csv, json, os, re, sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from india_surnames import skey, sayable, NOT_SURNAME, SOUTH_SURNAMES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sources", "india_surnames", "lastname_langs_india.csv")
DATA = os.path.join(os.path.dirname(ROOT), "data")
MIN = 300

# read one by one (the surnames found 1,500 times or more here, which the full table's cleaning had already
# turned down or missed): machine spellings and words that are not surnames
SLIPS = set("""yena debonath malika bishwala mulkharji vomik santara sotara urano nokshor murrm hemaram muramu lakshor
paramanik nahaka ruidis purakait harijana harijan mazhi paja mahananda torofdar orama bosumatri shatapathi vind urav
sohees debshormi badyakor khalakho ozha borbhuia chakrabosti paramar rajoyad horizon saphui pasad namoh kahara kark
kisk nomoh maarjit haoladar gamaang malaqar kujura borobhuia banra durlav protihar fokir acharsya dhaakad bishwasa
karikara raikavar varnaval achaya inavati rudro agranchala kashipalia dolpoti biruva vaski shribastab hembaram
gadanayka narjini aind agorowala dhevar bauldis mahaladar projapoti kapat namata botbyal amata rikiyason bahardar
vaske chalan mahaton dhabok kopat purohita raykavar pashman deoghoriya mahalika shidev kavareti barnaval bhakshor
deshoyali bauldas kamakar abbass vagti hord banachor cheek veen kalet shasamal porval talavar tamasoy gajul kuvar
rongjit marndi samada char bajara chaukase angkur ivanati kongsobonik rupini viruva bakuli uddei jongko hanche gochi
halsana pancheshwar lilhaare dishri mantal konagadi irapachi apat taadising chah tokbi amanda kharsel pakirda gahana
parabhue machuar ahke banara baursi adity dort ehmad vaitha kabat boshumotabi basumotavi birbanshi debsingh dandpat
baowali chel ransingha chatomba vesra darshama tadar pandita dasbairagya garvaal aharvaar goranj kandapal jarika
gulimaji kodah bajbanshi yala nebar aruk mohish majumdara vankhede sink chahbiya belvanshi jayasaval seedam tichh
singmura gehalot singhabu vanshakar indoyar halsna kaibartya dusad ivane barnowal porbot patron gorat dolbera bohoman
namohshudro reowani aujha bosam singad shrimoni mahakhuda bosumata deowashi bornowal gantaayta araha doptori lahajal
manasinga ravul charmakar shobji nathashami bornojol disadhikari jakkul pasban kuladip digarse polmol rongjon parvej
hembham tumdaam allda halaba raash kajli odhikari daimabi vanakhede alda nagbanshi kaibartyo ajmeer muthamajhi jammu
inglen bishwakami keervaniya badarait mugta nomdis aguan cherova adabar bishwoshormi chanak parmjeet marvi paldhi
subujhi bentakar banrji joyaddar kabara narvariya narjavi mesh bripathi juaad angu borolskar khansama gilar valikar
shobkar rajbhod panditi vadhavani ohdar paasham eegala hemvam bolpobho agaval shagadia rajmolpo haladara kapardar
namta gochar nomodas khashkel pujahar krisno bisbal""".split())
# and the rest, read the same way: machine spellings, first names, and words that are not surnames
SLIPS |= set("""adyuad minyaaka miniaaka chaagule shuklobaidyo khanraat uthaansing yobin kaithavas joydhor udadeen ahaake
dhok khursheed khaatarkar parimanika chisanh bandichhod bandichhor joshoyara joysoyara shilshormi guhthakurta lokkhon
ostagar balabantaraay desrokar malodas bazkhak kerketthara ghattanaayak choukidar chualasingh mahraaj chataji chatajji
chatargi chatrji ranabida vrijia yuvanati tagru deowanji deoyanji bahguna dhich usarethe taspo virehor musib
baheshwar somakunvar somakuvar aade maanmode gripta haazara dhaboldeb rizwaan farakre induyar karapentar jugli
amaliyar hanahaga bhindvaar mashahari mushahari mashahabi mushahabi deborsoma kuafir difucha lekthe sumnyan khdal
polpe tuvid gadhevwal ibnaati ahirvaal lovanshi lauvanshi lavavanshi lavaaniya lauh swargiyabi norsundor rajbhopa
sehkon josph basphod bashfod brojobashi sauern murkhaji pavanar najinari kulvinder kulvant yaaseen taajan bansinh
gakendra harinakhede banichula marbhi nyayban agranjala tish filipp dalaneka purvaar poudvaar podvaar sundararay
paron sutrodhoro chinaagun chiragun onumu himirika jaripiti althi avasya sensharmi lahayal mazharbhuia mazharbhouia
shilsharma chikboraik chikbordaik chikbordike maathankar ronbaj bansaphor faudar varjo borkondaj sharanagat bhujva
mandarah mohishal bagasinga baghasingha kisporta kispotra kisapata kispota debosihoh zahaan bosumllik mahishyadas
mahishya mahishyo prepeka aazam buvaade purkaisth kondakel shobdokor ponchadhyayi chaparashi agorbala agorobal
agarbala daharval aboh negaban venkatasubbaiah venkateshan marimuttu pazhaniyappan peethambaran shukladas danieal
khakalari khakholari khakhlabi hajbika krong rekhung nomohdas satbhaya agwal kurmiyar zirdo dhagad vitiria vitria
nagabansha phulabansha tatvaan gaaniger bonikyo orchu nigaval ningaval pious baniaini beniani satik sumbroi sumbruai
akham gumanasingha begama trigun vaasaki akbab mahanaaek ugursandi vasphor bosphor hardaha jebisow sidisow sidasow
topopo hatila hatile fret kardaar socia deshowali pigunwa piguwa sonbigrohi abraar handol bagish haraka hamsay klein
rajvad ployan chelaani kormodok chanachana gamez hemnnam mahamalika ogri vanarji banaraji yunati gripara hanumana
game palatasingha paltasing rabon kahalsingha surajuse choliha cheai chihura rosaili trashidev buhphang gonj gonjan
hachda raksa toktabai champabhi pavor gomsta namashrudra kesprai kalapahor kharpran rangva adaladar bojor tirgaam
vidyant kaibarbha dafali mahapakro mahapanro akunji pratihas sympli pavaraavu tohabildar itta muriyari dhanaphula
peerajade atkom likmabam paave muvel bhasticharshya sanagahi suschi mohlanbish ogosti flago hapdagda saratakhar
gadnaayk osik pronma jugraan kuladipa bhabasagar bhavedi chartuvedi hareka achardhya gosaim borgowari badachat
hebram sahagal jatagar ghatuaari binjhaade dasmodok paalababu ghatobal narayandebo phuritshabam daulagufu nyorak
pahava fonglosha nyicyor pujen agor ikraam heruk arinda pedasingu upvanshi owari gradav bahub bommalata gothval
kuchlyan sagabala shurubaidya baseda dalabe hanvat regon uzir davivedi bhutkumar deupa surujal venuh blah kharjana
wazpaiyi odurakulia chapati eedig kangraalkar jojaph kuracha chaubisa porjali ubnare bagarbh patrlekha sihach
simepurushkar duchok disvaah musup eepi geert apum chaitom maikapa kamdak gharicha praska jartha wayenbam uchai kabak
kapdi malgop marnra marnri bahuka kikku yaheke demta hudati hudaite mezhan dikpoti digpoti nandika majila majilya
suhula visvas chatrabarti bahanda kramcha kahali koronga hasanda azahar faruq mudasim afaak banvasi""".split())
SOUTH_LANGS = {"kannada", "telugu", "malayalam", "tamil", "tulu"}
MACHINE = re.compile(r"(aa|ee|oo)$|m[kg]|aa.*aa")
OPEN2 = set("bh ch dh gh jh kh ph sh th rh lh mh nh wh sr pr br tr dr gr kr fr vr sw sm sn st sp sk sl gy ty vy dy ny ky py by my hy jy dw tw kw bl fl gl pl kl cl".split())
SLIP = re.compile(r"(nv|rv|lv|mv|hv)$|^(ch|b|m|k|g|p)ya|zar$|^[a-z]{1,3}$")
# a name may end in one consonant, a doubled one, one with h, or nd nt ng nk nj rd rt rk rg rm rn rl ld lk lt st sk
END = re.compile(r"([aeiouy]|[aeiouy][^aeiouy]|(.)\2|[^aeiouy]h|n[dtgkj]|r[dtkgmnl]|l[dkt]|s[tk])$")


def dist(a, b, cap):
    """edit distance, or cap + 1 when it is more than cap"""
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        if min(cur) > cap:
            return cap + 1
        prev = cur
    return prev[-1]


def skel(w):
    """first letter, consonants in order (an h after a consonant is breath) and the number of vowel sounds"""
    return (w[0], re.sub(r"(.)\1", r"\1", re.sub(r"[aeiouyw]", "", re.sub(r"(?<=[^aeiou])h", "", w))),
            len(re.findall(r"[aeiouy]+", w)))


def main():
    old = json.load(open(os.path.join(DATA, "surnames.json"), encoding="utf-8"))
    old = [r[:4] for r in old if len(r) < 5]          # rerun safe: drop what this script added before
    have = {skey(r[0].lower()) for r in old}
    have_sp = {r[0].lower() for r in old}
    have_sk = {skel(r[0].lower()) for r in old}

    first = defaultdict(int)
    more = json.load(open(os.path.join(DATA, "names-more.json"), encoding="utf-8"))
    for r in more["rows"]:
        first[r[0].lower()] += r[1] + r[2]
    given = set()
    for r in json.load(open(os.path.join(DATA, "directory.json"), encoding="utf-8")):
        for sp in str(r[1]).split("|"):
            first[sp.lower()] = max(first[sp.lower()], r[9] or 0)
        if "P" in r[5]:
            given.update(x.lower() for x in str(r[1]).split("|"))

    groups = defaultdict(list)
    with open(SRC, encoding="utf-8") as f:
        rd = csv.reader(f)
        head = next(rd)[1:]
        for row in rd:
            s = row[0].strip().lower()
            try:
                v = [float(x) for x in row[1:]]
            except ValueError:
                continue
            n = sum(v)
            if n < 20 or not s or not sayable(s) or s in NOT_SURNAME:
                continue
            groups[skey(s)].append((s, n, dict(zip(head, v))))

    dropped, out = defaultdict(int), []
    for k, sps in groups.items():
        tot = sum(n for _, n, _ in sps)
        if tot < MIN:
            continue
        if k in have or any(s in have_sp for s, _, _ in sps):
            dropped["already in the list"] += 1
            continue
        clean = [r for r in sps if not MACHINE.search(r[0]) and not SLIP.search(r[0]) and END.search(r[0])
                 and (r[0][0] in "aeiou" or r[0][1] in "aeiouy" or r[0][:2] in OPEN2)]
        if not clean or max(r[1] for r in clean) < 0.1 * tot:
            dropped["only machine-made spellings"] += 1
            continue
        disp = max(clean, key=lambda r: r[1])[0]
        if skel(disp) in have_sk or (disp + "h") in have_sp or re.sub(r"n(h|g)?$", "ngh", disp) in have_sp:
            dropped["another spelling of one in the list"] += 1
            continue
        lc = defaultdict(float)
        for _, _, sh in sps:
            for l, x in sh.items():
                lc[l] += x
        if first.get(disp, 0) >= 0.45 * tot:
            dropped["a first name"] += 1
            continue
        south = sum(lc[l] for l in SOUTH_LANGS) / tot
        if disp not in SOUTH_SURNAMES and ((disp in given and south >= 0.5) or lc["tamil"] / tot >= 0.5
                                           or (south >= 0.5 and re.search(r"(kumar|raj|samy|swamy|sami|swami)$", disp))):
            dropped["a given name (South)"] += 1
            continue
        if re.search(r"kumari$", disp):
            dropped["a woman's given name"] += 1
            continue
        out.append([disp, int(round(tot)), "", "", "p"])
    out.sort(key=lambda r: -r[1])
    # among the new ones: a rarer spelling of the same sounds goes into one twice as common
    big = {}
    keep = []
    for r in out:
        o = big.get(skel(r[0]))
        if o and o[1] >= 2 * r[1]:
            o[1] += r[1]
            dropped["another spelling of a new one"] += 1
            continue
        big.setdefault(skel(r[0]), r)
        keep.append(r)
    # a slip of a much commoner surname, one letter off (Debonath / Debnath, Banrji / Banerji, Bripathi /
    # Tripathi): left out when the other is found ten times as often (counts here are about a third)
    ref = [(r[0].lower(), 3 * r[1]) for r in old] + [(r[0], r[1]) for r in keep]
    near = []
    for r in keep:
        w, cap = r[0], 1
        if any(o != w and n >= 10 * r[1] and dist(w, o, cap) <= cap for o, n in ref):
            dropped["a slip of a commoner surname"] += 1
            continue
        if w in SLIPS:
            dropped["checked by hand: a machine spelling or not a surname"] += 1
            continue
        near.append(r)
    out = sorted(([r[0].capitalize()] + r[1:] for r in near), key=lambda r: -r[1])
    print(len(old), "kept from before;", len(out), "added (found at least", MIN, "times);", dict(dropped))
    allr = old + out
    js = json.dumps(allr, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(DATA, "surnames.json"), "w", encoding="utf-8").write(js)
    open(os.path.join(DATA, "surnames.js"), "w", encoding="utf-8").write(
        'window.NAMEDATA=window.NAMEDATA||{};window.NAMEDATA["surnames"]=' + js + ";\n")


if __name__ == "__main__":
    main()
