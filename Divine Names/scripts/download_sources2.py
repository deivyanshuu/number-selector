"""Second set of sources (names of every community, usage data, myth references).

Downloads into ../sources and writes sources/MANIFEST2.csv (file, url, bytes, sha256, note, date).
Files that are already there are not downloaded again. Run with:  python -I download_sources2.py
Sites that refuse scripts (SSA, BabyCenter, Alberta, BC Gov) are not used: no header tricks.
"""
import csv, datetime, hashlib, os, subprocess, sys, time, urllib.parse
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sources"))
UA = "NameResearchScript/1.0 (personal, low-volume research)"
GH = "https://raw.githubusercontent.com"


def get(url, tries=6):
    for i in range(tries):
        p = subprocess.run(["curl", "-sS", "-L", "-A", UA, "--max-time", "900", "-w", "\n%{http_code}", url], capture_output=True)
        body, _, code = p.stdout.rpartition(b"\n")
        code = code.decode().strip()
        if p.returncode == 0 and code == "200":
            return body
        if code in ("429", "503", "502") or p.returncode != 0:
            time.sleep(15 + 10 * i); continue
        raise RuntimeError(f"HTTP {code}: {url}")
    raise RuntimeError("gave up: " + url)


rows = []
def save(url, rel, note=""):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or os.path.getsize(path) < 100:
        data = get(url); time.sleep(1)
        open(path, "wb").write(data)
    data = open(path, "rb").read()
    rows.append([rel.replace("\\", "/"), url, len(data), hashlib.sha256(data).hexdigest(), note])
    print(len(data), rel)


# 1. Amarakośa as synonym sets (ashtadhyayi.com data, GitHub)
save(GH + "/ashtadhyayi-com/data/master/kosha/amara.json", "ashtadhyayi/amara.json",
     "Amarakośa with word, gender and synonym lists per verse (ashtadhyayi.com)")

# 2. Cologne Digital Sanskrit Dictionaries: name dictionaries
CSL = GH + "/sanskrit-lexicon/csl-orig/master/v02/"
for d, note in [("pe", "Vettam Mani, Purāṇic Encyclopaedia (1975), stories of every Purāṇic and epic person"),
                ("inm", "Sörensen, Index to the Names in the Mahābhārata (1904)"),
                ("vei", "Macdonell & Keith, Vedic Index of Names and Subjects (1912)"),
                ("pui", "Purāṇa Index (Dikshitar)")]:
    save(CSL + f"{d}/{d}.txt", f"cologne/{d}.txt", note)
    save(CSL + f"{d}/{d}header.xml", f"cologne/{d}header.xml")

# 3. GRETIL texts (Göttingen): epics, Purāṇas, Kāvya, Buddhist name hymns, a plant thesaurus
G = "https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/"
for f, note in [
    ("sa_maJjuzrInAmasaMgIti.txt", "Mañjuśrīnāmasaṃgīti (Buddhist names hymn)"),
    ("sa_tArAbhaTTArikAnAmASTottarazatakastotra.txt", "108 names of Tārā (Buddhist)"),
    ("sa_108-buddhist-stotras.txt", "108 Buddhist stotras"),
    ("sa_buddhist-stotras.txt", "Buddhist stotras"),
    ("sa_namaskAraikaviMzatistotra.txt", "21 praises of Tārā"),
    ("sa_tArAsragdharAstotra.txt", "Sragdharā hymn to Tārā"),
    ("sa_narahari-rAjanighaNTu.txt", "Rājanighaṇṭu (names of plants and flowers)"),
    ("sa_puruSottamadeva-ekAkSarakoza.txt", "Ekākṣarakośa"),
    ("sa_bhAgavatapurANa.txt", "Bhāgavata Purāṇa"),
    ("sa_brahmANDapurANa.txt", "Brahmāṇḍa Purāṇa"),
    ("sa_harivaMza.txt", "Harivaṃśa"),
    ("sa_jayadeva-gItagovinda.txt", "Gītagovinda"),
    ("sa_kAlidAsa-kumArasaMbhava.txt", "Kumārasambhava"),
    ("sa_kAlidAsa-raghuvaMza.txt", "Raghuvaṃśa"),
    ("sa_liGgapurANa1-108.txt", "Liṅga Purāṇa"),
    ("sa_mArkaNDeyapurANa1-93.txt", "Mārkaṇḍeya Purāṇa (with Devīmāhātmya)"),
    ("sa_rAmAyaNa.txt", "Vālmīki Rāmāyaṇa"),
    ("sa_viSNupurANa.txt", "Viṣṇu Purāṇa"),
    ("sa_zivapurANabooks-1-and-7.txt", "Śiva Purāṇa books 1 and 7"),
    ("sa_avadAnazataka.txt", "Avadānaśataka (Buddhist stories)"),
    ("sa_azvaghoSa-saundarAnanda-edmatsunami.txt", "Saundarananda (Aśvaghoṣa)"),
    ("sa_kalpadrumAvadAnamAlA.txt", "Kalpadrumāvadānamālā")]:
    save(G + f, "gretil/corpus/" + f, note)
for i in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18]:
    save(f"https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/2_epic/mbh/mbh_{i:02d}_u.htm",
         f"gretil/corpus/mbh_{i:02d}_u.htm", f"Mahābhārata (BORI critical ed.) book {i}")

# 4. Wiktionary (via kaikki.org extracts, CC BY-SA): proper names with etymology
K = "https://kaikki.org/dictionary/"
save(K + "English/pos-name/kaikki.org-dictionary-English-by-pos-name.jsonl", "wiktionary/en_names.jsonl",
     "English Wiktionary proper names (given names with origin and meaning)")
for L in ["Arabic", "Urdu", "Persian", "Hindi", "Punjabi", "Hebrew", "Sanskrit", "Bengali", "Marathi", "Gujarati",
          "Tamil", "Telugu", "Kannada", "Malayalam", "Odia", "Nepali", "Assamese"]:
    save(K + f"{L}/pos-name/kaikki.org-dictionary-{L}-by-pos-name.jsonl", f"wiktionary/{L}_names.jsonl",
         f"{L} Wiktionary proper names")

# 5. Bible people and Easton's Bible Dictionary (Theographic Bible Metadata, GitHub)
TB = GH + "/robertrouse/theographic-bible-metadata/master/"
save(TB + "json/people.json", "bible/people.json", "every person in the Bible, with gender and verses")
save(TB + "json/easton.json", "bible/easton.json", "Easton's Bible Dictionary (1897, public domain)")
save(TB + "LICENSE", "bible/LICENSE", "CC BY-SA 4.0")

# 6. Baby names actually given in recent years (government open data)
save("https://data.ontario.ca/dataset/4d339626-98f9-49fe-aede-d64f03fa914f/resource/acc72e92-3100-4a04-8f5f-4fad9cd77cc5/download/baby_names_-_female_.csv",
     "modern/ontario_female.csv", "Ontario (Canada) baby names, girls, Open Government Licence - Ontario")
save("https://data.ontario.ca/dataset/eb4c585c-6ada-4de7-8ff1-e876fb1a6b0b/resource/5d8b8ece-fa01-43c5-955b-4b642b28c559/download/baby_names_-_male.csv",
     "modern/ontario_male.csv", "Ontario (Canada) baby names, boys")
ONS = "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/datasets/babynamesenglandandwalesbabynamesstatistics"
for p in ["boys/2016/adhocallbabynames1996to2016.xls",
          "boys/2017/2017boysnames.xls", "boys/2018/2018boysnames.xls", "boys/2019/2019boysnames.xlsx",
          "boys/2020/2020boysnames.xlsx", "boys/2021/2021boysnamesupdated1.xlsx", "boys/2022/boysnames2022.xlsx",
          "boys/2023/boysnames2023.xlsx", "boys/2024/boysnames2024.xlsx", "boys/2025/2025boysbabynames.xlsx",
          "girls/2017/2017girlsnames.xls", "girls/2018/2018girlsnames.xls", "girls/2019/2019girlsnames.xlsx",
          "girls/2020/2020girlsnames.xlsx", "girls/2021/2021girlsnames.xlsx", "girls/2022/girlsnames2022.xlsx",
          "girls/2023/girlsnames2023.xlsx", "girls/2024/girlsnames2024.xlsx", "girls/2025/2025girlsbabynames.xlsx"]:
    save(ONS + p, "modern/ons/" + p.split("/")[0] + "_" + p.split("/")[-1],
         "Office for National Statistics, baby names in England and Wales (Open Government Licence)")

# 7. Wikidata (CC0) through the QLever SPARQL endpoint: given names of Indian citizens, with counts
Q = ('PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX wd: <http://www.wikidata.org/entity/> '
     'PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> SELECT ?gn ?en (COUNT(DISTINCT ?p) AS ?c) WHERE { '
     '?p wdt:P27 wd:Q668 . ?p wdt:P735 ?gn . OPTIONAL { ?gn rdfs:label ?en . FILTER(LANG(?en)="en") } } '
     'GROUP BY ?gn ?en ORDER BY DESC(?c)')
save("https://qlever.dev/api/wikidata?" + urllib.parse.urlencode({"query": Q, "action": "csv_export"}),
     "wikidata/india_gn_counts.csv", "Wikidata: given names of people with Indian citizenship, with counts")

# 8. English Wikipedia pages used as references for small fixed lists (CC BY-SA)
for t in ["Names of God in Islam", "Prophets and messengers in Islam", "Tirthankara", "Sikh gurus", "Amesha Spenta",
          "Yazata", "Nakshatra", "Navagraha", "List of Hindu deities", "Twelve Imams", "Ahl al-Bayt", "Panj Pyare",
          "List of biblical names", "Calendar of saints", "Saint Thomas Christians", "Mahavira", "Dashavatara",
          "Matrikas", "Mahavidya", "Navadurga", "Ashta Lakshmi", "Adityas", "Vasu", "Rudras"]:
    save("https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode({"title": t, "action": "raw", "redirects": "1"}),
         "wikipedia/" + t.replace(" ", "_") + ".wiki", "English Wikipedia: " + t)

today = datetime.date.today().isoformat()
with open(os.path.join(ROOT, "MANIFEST2.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["file", "source_url", "bytes", "sha256", "note", "downloaded"])
    for r in rows: w.writerow(r + [today])
print("files:", len(rows))
