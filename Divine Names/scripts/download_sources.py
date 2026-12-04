"""Download all source texts into ../sources and write a MANIFEST.csv (url, file, bytes, sha256, date)."""
import csv, hashlib, io, json, os, sys, time, urllib.parse, urllib.request, urllib.error, datetime
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sources"))
UA = "NameResearchScript/1.0 (personal, low-volume research; python-urllib)"
GH = "https://raw.githubusercontent.com"

def get(url, tries=6):
    # curl is used because Python's urllib is very slow on this machine's network stack
    import subprocess
    for i in range(tries):
        p = subprocess.run(["curl", "-sS", "-L", "-A", UA, "--max-time", "900", "-w", "\n%{http_code}", url],
                           capture_output=True)
        body, _, code = p.stdout.rpartition(b"\n")
        code = code.decode().strip()
        if p.returncode == 0 and code == "200":
            return body
        if code in ("429", "503") or p.returncode != 0:
            time.sleep(10 + 5 * i); continue
        raise RuntimeError(f"HTTP {code}: {url}")
    raise RuntimeError("gave up: " + url)

rows = []
def save(url, rel, note=""):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        data = get(url); time.sleep(0.7)
        open(path, "wb").write(data)
    data = open(path, "rb").read()
    rows.append([rel.replace("\\", "/"), url, len(data), hashlib.sha256(data).hexdigest(), note])
    print(len(data), rel)

# 1. StotraSamhita nāmāvalis (proofread, GitHub stotrasamhita/namavali-manjari)
NM = GH + "/stotrasamhita/namavali-manjari/master/"
mapping = get(NM + "docs/stotra-namavali-mapping.csv").decode("utf-8")
save(NM + "docs/stotra-namavali-mapping.csv", "stotrasamhita/namavali-manjari/stotra-namavali-mapping.csv")
save(NM + "README.md", "stotrasamhita/namavali-manjari/README.md")
save(NM + "nAmA.pdf", "stotrasamhita/namavali-manjari/nAmA.pdf", "compiled book of all nāmāvalis")
stotras = set()
for r in csv.DictReader(io.StringIO(mapping)):
    if not r["namavali_file"].strip(): continue
    save(NM + r["namavali_file"], "stotrasamhita/namavali-manjari/" + r["namavali_file"], r["text"])
    if r["stotra_source"].startswith("stotra-sangrahah/"):
        stotras.add(r["stotra_source"].split("/", 1)[1])
save(NM + "1000/Ganga_1000.tex", "stotrasamhita/namavali-manjari/1000/Ganga_1000.tex", "Gaṅgā Sahasranāma (not in mapping csv)")
# 2. StotraSamhita stotras (verse texts the nāmāvalis are drawn from) + all Sahasranāma stotras
for s in ["stotras/big/SuryaSahasranamaStotram.tex", "stotras/big/ShivaSahasranamaStotram-VishnuKrtam.tex"]:
    stotras.add(s)
SS = GH + "/stotrasamhita/stotra-sangrahah/master/"
for s in sorted(stotras):
    save(SS + s, "stotrasamhita/stotra-sangrahah/" + s)

# 3. GRETIL: Mahābhārata, BORI critical edition, Book 13 (Anuśāsanaparvan): 13.17 Śiva-, 13.135 Viṣṇu-sahasranāma
save("https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/2_epic/mbh/mbh_13_u.htm", "gretil/mbh_13_u.htm",
     "Mahabharata critical ed. (BORI), Book 13, Unicode")

# 4. Sanskrit Wikisource (raw wikitext)
WS = ["श्रीललितासहस्रनामस्तोत्रम्", "श्री ललितासहस्रनामस्तोत्रम्",
      "श्रीललितासहस्रनामस्तोत्रम् (सौभाग्यभास्करव्याख्यासहितम्)",
      "आञ्जनेयसहस्रनामावलिः", "श्री आञ्जनेय सहस्रनामस्तोत्रम्", "वेङ्कटेश्वरसहस्रनामावलि",
      "गायत्री सहस्रनामावली", "श्रीगायत्रीसहस्रनामस्तोत्रम्", "लक्ष्मीनृसिंहसहस्रनामावलि",
      "गोपालसहस्रनामस्तोत्रम्", "कृष्णसहस्रनामस्तोत्रम् (गर्गसंहिता)", "श्री सुब्रह्मण्य सहस्रनाम स्तोत्रम्",
      "जगन्नाथसहस्रनामस्तोत्रम्", "कुमारीसहस्रनामस्तोत्रम्", "दकारादिदत्तसहस्रनामस्तोत्रम्"]
for t in WS:
    url = "https://sa.wikisource.org/w/index.php?" + urllib.parse.urlencode({"title": t, "action": "raw"})
    time.sleep(1.5)
    save(url, "wikisource/" + t.replace(" ", "_") + ".wiki")

# 5. Cologne Digital Sanskrit Dictionaries (GitHub sanskrit-lexicon/csl-orig, CC BY-SA 4.0)
CSL = GH + "/sanskrit-lexicon/csl-orig/master/v02/"
save(CSL + "mw/mw.txt", "cologne/mw.txt", "Monier-Williams Sanskrit-English Dictionary (1899)")
save(CSL + "mw/mwheader.xml", "cologne/mwheader.xml")
save(CSL + "ap90/ap90.txt", "cologne/ap90.txt", "Apte Practical Sanskrit-English Dictionary (1890)")
save(CSL + "ap90/ap90header.xml", "cologne/ap90header.xml")

# 6. Public-domain printed editions on the Internet Archive (Theosophical Publishing House, Adyar)
IA = "https://archive.org/download/"
for ident, fname, rel, note in [
    ("Vishnu.Sahasranama.with.the.Bhasya.of.Sankaracharya", "Vishnu.Sahasranama.with.the.Bhasya.of.Sankaracharya.pdf",
     "books/Vishnu_Sahasranama_Sankara_Bhashya_tr_R_Ananthakrishna_Sastry_1927.pdf", "1927, public domain"),
    ("Vishnu.Sahasranama.with.the.Bhasya.of.Sankaracharya", "Vishnu.Sahasranama.with.the.Bhasya.of.Sankaracharya_djvu.txt",
     "books/Vishnu_Sahasranama_Sastry_1927_OCR.txt", "OCR text of the above"),
    ("LalitaSahasranamaWithBhaskarRaiCommentary1925AnantaSastry", "Lalita Sahasranama with Bhaskar Rai Commentary 1925 - Ananta Sastry.pdf",
     "books/Lalita_Sahasranama_Bhaskararaya_tr_R_Ananthakrishna_Sastry_1925.pdf", "1925 2nd ed., public domain"),
]:
    save(IA + ident + "/" + urllib.parse.quote(fname), rel, note)

# 7. Amarakośa (Amarasiṃha's Nāmaliṅgānuśāsana), the classical Sanskrit thesaurus - GRETIL
save("https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_amarasiMha-nAmaliGgAnuzAsana.txt",
     "gretil/amarakosha_namalinganushasana.txt", "Amarakośa, GRETIL plain text")

today = datetime.date.today().isoformat()
with open(os.path.join(ROOT, "MANIFEST.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["file", "source_url", "bytes", "sha256", "note", "downloaded"])
    for r in rows: w.writerow(r + [today])
print("files:", len(rows))
