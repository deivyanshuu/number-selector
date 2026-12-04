# Divine names: Sahasranāmas and other name lists

Built 2026-12-03. This folder holds 18,144 name entries taken from 60 traditional name lists of deities. They merge into 13,558 unique names (one row per name and gender). 4,382 of these are verified by 3 or more independent sources, and 5,339 by 2.

## Open this first

| File | What it is |
|---|---|
| `Divine_Names_Master.xlsx` | The workbook. Its sheets: *Read me*, *Baby-name shortlist* (3,865 names), *Master list*, *All entries*, *Sources*, *Books* |
| `baby_name_shortlist.csv` | Single-word names, 2–5 syllables, verified by 3+ sources |
| `divine_names_master.csv` | Every unique name with its spellings, meaning, where it occurs and how it was verified |
| `all_entries.csv` | Every line of every list in the original order, with the original nāmāvali text |

## The lists used

**Sahasranāmas (1000 names):**
- Viṣṇu, from the Mahābhārata
- Śiva, from the Mahābhārata
- Lalitā, from the Brahmāṇḍa Purāṇa
- Sarasvatī, from the Skanda Purāṇa
- Rāma, from the Ānanda Rāmāyaṇa
- Ṣaṇmukha (Skanda), from the Skanda Purāṇa
- Gaṅgā
- Gakārādi Gaṇapati
- Vakratuṇḍa Mahāgaṇapati
- Āñjaneya (Hanumān)
- Veṅkaṭeśvara
- Gāyatrī
- Lakṣmī-Nṛsiṃha

**Triśatī (300 names):** Lalitā.

**Aṣṭottaraśata (108 names), 45 lists:** Lakṣmī, Durgā, Sarasvatī, Sītā, Rāma, Kṛṣṇa, Śiva, Gaṇapati, Subrahmaṇya, Sūrya, Hanumān, Gaṅgā, Tulasī, Godā, Annapūrṇā, Kāmākṣī, Dakṣiṇāmūrti, Dhanvantari, Kubera and others. The *Sources* sheet lists all of them.

## Sources (all downloaded, see `sources/MANIFEST.csv` for URLs, sizes and SHA-256)

| Source | Why it can be trusted |
|---|---|
| **StotraSamhita** `namavali-manjari` and `stotra-sangrahah` (GitHub) | Proofread Devanāgarī editions of nāmāvalis and stotras, typeset in LaTeX. Most of the lists come from here. |
| **GRETIL**, Göttingen University: *Mahābhārata*, BORI critical edition, Book 13 | Scholarly standard text. Used to check the Viṣṇu (13.135) and Śiva (13.17) Sahasranāmas. |
| **Sanskrit Wikisource** | Lalitā (2 editions, plus Bhāskararāya's commentary), Āñjaneya, Veṅkaṭeśvara, Gāyatrī, Lakṣmī-Nṛsiṃha. Lower editorial quality, so these names count as verified only when other sources agree. |
| **Monier-Williams** (1899) and **Apte** (1890) dictionaries, from Cologne Digital Sanskrit Dictionaries | Used to check the spelling and meaning of every name. |
| R. A. Sastry (tr.), *Vishnu Sahasranama with Śaṅkara's Bhāṣya*, Theosophical Publishing House, 1927 | Public domain. Used to cross-check the Viṣṇu names. |
| R. A. Sastry (tr.), *Lalitā Sahasranāma with Bhāskararāya's commentary*, TPH, 1925 | Public domain. Kept for reading only, because its OCR text is unusable. |

**Baby-name books.** The respected modern name books are copyrighted, so they were *not* downloaded. These are Nityānanda Miśra, *Sunāma: Beautiful Sanskrit Names* (Bloomsbury), and Maneka Gandhi, *The Penguin Book of Hindu Names*. The copies on archive.org are borrow-only or unauthorised uploads. They are listed on the *Books* sheet.

**sanskritdocuments.org** refuses automated downloads, so it was not used.

## How each name was verified

1. **Back to the name form.** A nāmāvali gives each name in the dative case ("…āya namaḥ"). Sanskrit grammar rules turn it back into the name: केशवाय → केशव, विष्णवे → विष्णु, साक्षिणे → साक्षी, आत्मने → आत्मा, श्रीमते → श्रीमान्, ललितायै → ललिता, सरस्वत्यै → सरस्वती. Where the ending is ambiguous, the dictionaries decide.
2. **A second text.** Each name is looked up in an independent text of the same hymn, where one exists. That may be the verse (stotra) form, the Mahābhārata critical edition, the 1927 translation, or the commentary. Most lists match at 94–100%. The *Sources* sheet gives the rate for each list.
3. **Dictionaries.** Each name is looked up in Monier-Williams and Apte. Long compound names are rarely headwords, so for those the final member of the compound is shown.
4. **Other lists.** A name found in several different lists gets one attestation per list.
5. **Status.** *Verified* means 3 or more independent sources, *Confirmed* means 2, and *Single source* means only one. Use single-source names with care.

## Spelling columns

- **IAST** is the exact scholarly transliteration.
- **English** is the usual name-book spelling: ā→a, ś/ṣ→sh, ṛ→ri, c→ch, and v→w after s/d/t/j/h/k (Saraswati, Ishwar, Swami).
- **Short form** is the Hindi-style spelling without the final -a (Keshav, Govind). It is given only where that is customary.
- **Other spellings** lists common alternatives (Sarasvati, Siva, Laxmi, Gyan, Sachidananda). These are useful for numerology.

## Alternatives to "-mātā" names (`mata_alternatives.csv`, sheet *Mata alternatives*)

This covers every goddess name that ends in *-mātā* ("mother"), such as Sarvamātā and Jaganmātā. Each one gets alternatives that keep the meaning "mother" exactly, built with correct sandhi.

**Words that may replace *mātā*:**
- **jananī**: Amarakośa 2.5.585 gives *janayitrī prasūr mātā jananī* as equals, and 1.1.63–64 gives both *lokamātā* and *lokajananī* as names of Lakṣmī.
- **ambā** and **ambikā**: Monier-Williams gives "a mother".
- **janayitrī**, **janitrī**, **prasū**: exact synonyms, but rarely used in names.
- **-sū** for Vīramātā only: Amarakośa 2.5.559 says *vīramātā tu vīrasūḥ*.

**Evidence levels:**
- **A**: the alternative is itself a name in the lists.
- **B**: it is a dictionary headword.
- **C**: it occurs in the texts.
- **D**: it is grammatically correct but not found in these sources.
- **X**: avoid it, because the dictionary gives it another meaning (*kāmajananī* = "betel-pepper").

**Words that do NOT keep the meaning:**
- *-īśvarī* / *-īśī* (Sarveśvarī, Sarveśī) mean "ruler", not "mother". They are real names in the lists, but the meaning changes.
- *-dhātrī* means "nurse / foster-mother". It is close to "mother" but not the same.

## Known limits

- Lalitā Sahasranāma: 994 of the 1000 names were separated. A few pairs are printed fused in the source edition.
- 45 entries are plural or mantra forms, such as "…ebhyo namaḥ" or "svāhā". They stay in *All entries* but are left out of the master list.
- The meaning shown is a short dictionary sense, chosen to prefer the sense that refers to the deity. For a few words the dictionary's first sense is a different homograph (for example *vṛddha*). Read the full entry before choosing a name.
- Some names describe fierce aspects, such as "slayer of demons". Read the meaning before choosing.

## Tagged names for the Name finder (added 2026-12-04)

The Name finder in Naam Ank Studio now searches a much larger set, and every name carries tags.

| File | What it is |
|---|---|
| `names_tagged.csv` | 79,621 names. Each has its meaning, the figure it names, that figure's story tags, community, origin, usage, name letter (nakṣatra, rāśi) and meaning tags |
| `all_spellings.csv` | 1,045,328 English spellings with the rule codes that made them. It is too many rows for Excel, so it is CSV only |
| `tags.csv` | The 4,324 tags, their groups, parents, how many names use them, and the story tags of each figure |
| `../data/*.json`, `../js/spell.js` | The same data in the form the studio page loads |

**Where the names come from**
- 30,214 Indic names:
  - names from the sacred lists;
  - persons named in Monier-Williams (*N. of …*);
  - modern Indian names.
- 6,097 Muslim, Christian, Jewish, Parsi, Sikh and Western names, from:
  - Wiktionary in 17 languages;
  - the Bible (Theographic / Easton);
  - the 99 Names;
  - Sikh name parts;
  - Indian Wikidata people.
- 43,310 new forms, each made by swapping one compound member for a synonym:
  - 3,202 of them are real words, found in the dictionaries or the GRETIL texts;
  - 40,108 are correct Sanskrit but not found anywhere. The finder leaves these out unless you tick them.

**Spelling codes:**

| Code | What it means | Examples |
|---|---|---|
| H | Hindi short form | Keshav |
| T | th for t | Geetha |
| S | s for ś | Siva |
| X | x for kṣ | Laxmi |
| G | gy/gn for jñ | Gyan |
| W | v kept after a consonant | Ishvar |
| C | ch for chh | Chaya |
| O | ou/ow for au | Sourav |
| R | ru for ṛ | Rushi |
| A | aa/ee/oo | Aarav |
| N | n for the nasal before s or h | Vansh |
| V | another spelling of a world name | |

**What the tags are, and how honest they are**
- **Meaning tags** come from the dictionary meaning:
  - 209 concepts (Light, Wisdom, Fierce …);
  - the meaning words under them;
  - the Amarakośa synonym groups.
- **Figure tags** say whose name it is. There are 1,123 figures:
  - Hindu deities;
  - epic characters;
  - sages;
  - Jain Tīrthaṅkaras;
  - Sikh Gurus;
  - prophets;
  - Bible people.
- **Story tags** describe a figure's life:
  - Rāma: exile, separation from the beloved;
  - Śani: slowness, justice, hardship;
  - Rādhā: separation, divine love.

  A story tag reaches a name only when the name is the figure's own name or epithet. A name that merely mentions a figure is "linked". Linked figures count only if you ask.
- **Community, origin, usage and name-letter tags** describe how the name is used, not what it means.
- About 4,300 tags are in use. That is short of the 5,000 hoped for. No tags were invented to reach the number.

**Meanings of world names** come, in this order, from:
1. A curated list of about 900 common names (`scripts/world_curated.py`). It uses standard name-dictionary meanings. Uncertain ones are marked "traditionally" or "uncertain".
2. Wiktionary etymologies.
3. The opening gloss of Easton's Bible Dictionary.

3,182 of the 6,246 world names have a meaning. The rest are shown as "No meaning recorded", rather than given a guessed one.

**Known limits**
- Long compound names get their meaning from their parts. For a few, the split is wrong. For example, *ābālagopaviditā* is shown as āp + āla …, but the correct split is ā-bāla-gopa-viditā, "known to all, even children and cowherds". Check long names in the dictionary.
- Communities of world names follow the form of the name (Yusuf is Muslim, Joseph is Christian/Jewish), not every dictionary that lists it.

Rebuild after the steps below with `world_meanings.py`, `easton_meanings.py`, `tagger.py`, `build_app_data.py`, then `export_csv.py`.

## Rebuilding

The scripts in `scripts/` are run with `python -I`:
1. `download_sources.py` downloads the sources.
2. `extract.py` extracts the names.
3. `analyze.py` converts and verifies them.
4. `build_outputs.py` writes the workbook and CSVs.

Intermediate files go in `work/`.
