# Naam Ank Studio: full handoff for the next AI

Written 2026-12-14 at the end of a long Claude Code session. Read this whole file before touching anything.
It tells you what the project is, how it works, the owner's rules (which are strict and must not be broken),
where everything lives, what was decided, and what is still pending.

The zip this file came in (`naam-ank-handoff.zip`) contains the working app, its data, the owner's course notes,
the data-building scripts and the test page. See section 11 for what is and is not inside.

---

## 1. What the project is

**Naam Ank Studio** is a single-file web app (`naam-ank-studio.html`, about 6,600 lines of HTML/CSS/JS, no build
step, no framework) for **name numerology** (Chaldean system, Indian practice). The owner is a numerology
practitioner who took a course; the app encodes their course notes and their personal judgements.

It does four big jobs:

1. **Analyse a person's name** against their date of birth (DOB): compounds, letter sounds, letter-number
   combinations, multiplication, name dasha, Ank Kundali (Lo Shu grid), first-letter rules, and a list of every
   rule from the notes (✕ = against a rule, ! = caution, ✓ = favourable).
2. **Name finder**: suggest new names (baby/person, stage, gamer, YouTube/creator handle, brand) that fit the DOB,
   the chosen master numbers, gender, community (Hindu, Muslim, Sikh, Christian, Jain, Buddhist, Parsi, Jewish,
   Other Indian, Western), tone (Modern / Classic / Traditional), region of India, meaning groups, etc.
3. **Name correction**: respell an existing name so it lands on a target compound while still sounding the same
   (same-sound respellings, recognised silent letters, small regional sound changes, middle letters, surname
   respelling, surname suggestions), plus "similar names" when spelling can't fix it.
4. **Review & compare**: 200 seeded practice cases, each with 10 brand-new names, 10 similar names and 10
   corrected names, which the owner votes on (👍/👎, verdict, comment) so the rules can be improved; plus a
   compare-and-calculate table for side-by-side fudging of several names.

Other tabs: Sounds (the 676 two-letter pair ratings grid), Combinations, Compound, Dasha, Ank Kundali,
First letters, Notes checks, Notes library (the course notes, searchable), Saved people, Ratings.

## 2. Where it lives

| Place | What | How to update |
|---|---|---|
| `C:\Users\cediv\Downloads\Numerology\` | The owner's local git repo (Windows). Main file `naam-ank-studio.html`. | edit, test locally |
| GitHub `deivyanshuu/number-selector` (public) | Same repo pushed to `main`. Served by GitHub Pages at `https://deivyanshuu.github.io/number-selector/`. Its `index.html` is a deliberate decoy "Number selector" grid; clicking **11, 22, 33 … 99 in order** opens `naam-ank-studio.html`. The owner wants the repo/site name NOT to resemble the studio (hidden by obscurity, free Pages). | commit + push to `main` |
| claude.ai artifact **"Naam Ank Studio"** | slug `99191f52-8942-4167-9cd9-f901b7638715`, URL https://claude.ai/artifact/KuW8PmT6ZeCTi6CN16TtkC . Files: `index.html` (= naam-ank-studio.html) + `data/directory.json`, `data/surnames.json`, `data/brands.json`, `data/creator.json`, `data/names-more.json`, `data/creative-learned.json` (all six on both live pages: the app falls back silently to a shorter name list when the last two are missing). Has an artifact database (db) where the owner's pair ratings live (doc `chart/ratings`) and saved people. | republish index.html |
| claude.ai artifact **"Naam Ank Review"** | slug `81eccba4-8bb0-491e-b13a-00f2cedde2a6`, URL https://claude.ai/artifact/H3XyarStZZtHrcV5JqTU69 . Same app built with `window.NAAM_REVIEW = 1` (opens on the Review tab, review header). The owner's votes/comments are stored in its db as docs `review/c<case number>`. | rebuild `review/index.html` from the studio, republish |

Both artifacts were last published 2026-12-14 and match the GitHub `main` exactly (checked by SHA-256 of the
data files and by publishing the same index.html).

**Rebuilding the review page:** copy `naam-ank-studio.html`, and replace the single line
`<title>Naam Ank Studio</title>` with these three lines (that is all the difference):

```html
<title>Naam Ank Review</title>
<meta name="claude:search" content="A review sheet of 200 practice naming cases: ...">
<script>window.NAAM_REVIEW = 1;</script>
```

`review/` is git-ignored (it is only for the artifact).

**After every change the owner expects:** test → commit and push to GitHub → republish BOTH artifacts.

## 3. The owner's rules (golden rules: never break these)

These come from the owner directly, often after they were angry that something was ignored. They override the
course notes where they conflict.

### 3.1 Data and privacy
- **Never commit the saved people list** (private people's names). It lives in the browser's localStorage and the
  artifact db, never in files. Never add it to git or to any document.
- Big inputs stay out of git: `Divine Names/sources/`, `Divine Names/work/`, `review/`, `*.zip`,
  `NumerologyNotes2PairCombo/` are git-ignored.
- The phone number field is NOT used in any calculation.

### 3.2 Numerology rules
- **Use the owner's own pair ratings first.** The owner rated all 676 two-letter pairs (+ longer sounds and 21 pair
  notes). Stored in the artifact db doc `chart/ratings`; the HTML also carries a built-in copy as a seed. Course
  sound remarks are only supplementary. (The owner was furious once when a "notes integration" pass ignored their
  ratings: "Did you ignore everything about our conversation before notes?")
- **Only two compounds count: the first-name compound and the full-name compound.** Never per word, never the
  surname alone.
- **Running name dasha always uses the full name.** Correction should also aim for a good running dasha at the
  person's current age.
- **Multiplication = the same letter twice IN A ROW** (AA in Aarav). A letter repeated elsewhere is not
  multiplication. The full-name count rules from the notes (D/M/T more than 2, NN, EEE, HHH, TTT, Z) are separate.
- **No letter twice in a row anywhere in the first 5 places** of the name ("First 5 places a big NO!!"), Aa
  included. This overrides the notes' "Aa allowed". It is a ✕.
- **Silent letters** (Hr as in Hrithik, Rh as in Rhea) are valid same-sound respellings, but only letters that are
  *recognised* as silent; you may not call any letter silent. Spellings must look like ones a family would write
  (no "Hreieta").
- **Start of name:** the special "Start of the name (three checks)" on the first two letters was REMOVED by the owner
  on 2026-12-16 ("it checks placements two times"). But the owner wants a negative opening pair SHOWN up front (2026-12-20): `startPair()` fills the
  "First two letters" tile, an alert on the Sounds tab and a report row. Never remove it; it is display only, not scored again. Letters are judged only by Placement theory, place by place.
  The first letter is still read against the Moolank (compulsory) and Bhagyank (secondary, a "!") in First alphabet.
  The finder's early start filter (`placeStartOk`) uses the 1st/2nd-letter placement rule against the target Name Number.
  **A and H as the first letter are exempt** ("special balancing alphabets, usable irrespective of DOB Mulank") —
  confirmed again by the owner on 2026-12-14 for the new letter boxes.
- Negative pairs after the opening pair are "!" ("minimize negative combinations"). Switches under
  "More number options" restore strict ✕.
- **Master numbers:** a person may have several; they are the numbers the name (and phone) are balanced on.
- **Compound 22 is NOT recommended** (it is a compound of 4, and a name is never balanced on 4). It is "bad".
- **Compounds in a name (owner, 2026-12-19), one function `nameCp(n, masters)`:** a compound on a master number scores
  higher; first `baseCp`: Moon compounds "!" (20 ✕), 16/61/18/19 "!", 17 ✕; then, with masters entered and the
  compound on none of them, one step down: good or neutral → "!", "!" → ✕. Phone too; birth day and Bhagyank use the base
  colour; the Raj Yoga tests use `cpInfo`.
- **There is no deal-breaker in names (owner, 2026-12-19):** every issue only costs points, by how serious it is. No cap, no
  "not recommended", no ranking of flagged names below all others. 4-6 is "a minor concern", 6-8 "a little bit bad". When
  fewer than 10 finder names pass every check, the best of the others fill the list. This replaces "deal-breaker" below.
- **How a name's combination is judged (`nameComboRows`):** the owner's own rating first (-1 = !, -2 = ✕); then a course score
  of -0.5, or -1 on a pair the table calls positive (5-8, 4-7), is a !; other -1 scores and the table's negatives are a ✕.
- **Letter-number combinations** (added 2026-12-07): in the full name, numbers that occur the same number of times
  form a combination (1-5, 2-4-5 …). They are judged with the Combination Theory table: strongly negative (1-4,
  1-8, 4-5, 4-8, 4-9, the 2-8-4 Kaal Sarp line) = ✕, and since 2026-12-17 EVERY negative combination is a ✕ too (owner: "any negative combination is a cross"), as is a pairing combination with a negative course score; positive (1-5 Raj Yog, 3-7, 5-6 …) adds to the
  score. They apply to the full name.
- "Sahasranama count" means names drawn from the Sahasranāma and other divine name lists; it is NOT a DOB counting
  method.

### 3.3 Suggestions
- **Every case must offer 10 options of each kind: 10 brand-new names, 10 similar names, 10 corrected names.**
- **Similar name =** (1) starting letters that suit the person's DOB AND (2) some of the old name's sound kept.
- **Real names before invented ones.** Random coined words are a last resort, always marked "coined".
- **No random words in creator/brand handles** (the owner hated "… Gang", "CosmicGank", "VenukaBit", "Zesara").
  Build handles only from meaningful parts: the channel theme's own words (Kitchen, Plays, Travels), curated
  leading words (Golden, Shree, Heritage), the person's own name, titles.
- The owner judges the finder by result counts: at least 10 names scoring 60+/100 with no ✕ for every DOB ×
  gender × community × category × master combination. Test across many dates (tests/finder-test.html).
- **Names:** the owner first (2026-12-06) wanted India-only names (voter-roll counts) and said "forget about
  US/Canada registry". On **2026-12-14 that changed**: they now want "the biggest collection of names ever": all
  Indian names worldwide, plus names used in the USA, UK, Canada etc., from any online source, and many more
  spellings. Keep the Region of India filter and label where each name comes from.

### 3.4 How to work with this owner
- They write casually and sometimes angrily; take the substance seriously. When something is unclear, ask
  (they literally said "What is it that you are not understanding? Ask me.").
- They want to SEE the calculations (combinations like 1-5, 2-4-5; full Ank Kundali) for every suggestion.
- Do not just report success: test with many real cases first and show counts.
- They are not technical about Git/hosting; explain in plain words.

## 4. Numerology model in the app (short)

- **Chaldean letter values** (no 9): A I J Q Y = 1, B K R = 2, C G L S = 3, D M T = 4, E H N X = 5, U V W = 6,
  O Z = 7, F P = 8.
- **Moolank (M)** = DOB day reduced; **Bhagyank (B)** = whole DOB reduced; zodiac number from the sign.
- **Compound** = sum of letter values (first name; full name). Compound meanings are a table built with
  `cpAdd([numbers], name, verdict good/ok/warn/bad, note)` (about 46 entries, ~line 2594).
- **Name compatibility chart** (`relation(a, b)` ~line 2788): friend / neutral / enemy between numbers.
- **Ank Kundali** = Lo Shu grid of the DOB digits (`kundali()` ~line 2821): missing/repeated numbers, planes,
  number of distinct numbers (5 ideal, 4 fine, 3 or less needs help).
- **Score out of 100 (rebuilt 2026-12-19, `ruleScore`):** compounds 25 (first and full name 12.5 each: 8 for the master number, 4.5 for the compound
  itself; no master entered = 5.6 of the 8) · key letters 20 (Rajyog 1 = 1st
  letter with the Name Number 8, 2nd letter with the 1st and NN 7, 9th with the 1st 5) · no negative combination 15 · dasha
  15 · Raj Yogas 15 (R2 3/2, R3, R4, R5, R7 3 each; from the "Raj Yogas in the name" group) · other 10. There are no
  deal-breakers: a negative combination costs 7 and a minor one 3, the 1st letter against the Moolank costs 5, `rs.fails`
  only lists the bigger issues, and names are ranked by score. Name correction: dasha no longer added twice; "Balance for"
  intentions (`CX_INTENT`); "Best names overall" merges respellings with similar names (`cxBestAll`); similar names also
  try middle names/letters. The finder keeps the raw scale internally (raw = (score − 45) / 1.3).
- **Checks** come from `candidateChecks(name, base, dob, noCombos)` (~line 4723), in groups: First alphabet,
  Start of the name (three checks), Name compounds, Sounds (your ratings), Multiplication, Letter counts,
  Letter-number combinations, DOB (Ank Kundali). Rules set by the DOB/surname are the same for every name of a
  case, so the review card's ✕ count shows what the *name* changes; "Open" shows everything.

## 5. Code map of naam-ank-studio.html (line numbers approximate, 2026-12-14)

| Lines | Section |
|---|---|
| 1–1100 | CSS (editorial "almanac" look, Newsreader type, ruled layout) and the HTML of every tab |
| 1105 | `<script type="text/plain" id="kbSrc">`: the course notes (notes-kb.md) embedded for the Notes library |
| 2536 | data tables: Chaldean values, compound table `CP` via `cpAdd`, C2 pair table, LINES3, ratings seed … |
| 2777 / 2792 | state, number helpers, `relation()` |
| 2814 | person: DOB, age, `kundali()` |
| 2912–3220 | ratings grid, rating buttons, combos list, notes, tally, sounds tab, combinations tab |
| 3215–3480 | compound tab, dasha tab, Ank Kundali (person card + tab) |
| 3486 | `firstThree()`: the three start-of-name checks |
| 3607 | notes knowledge base (search) |
| 3769–4120 | rules from the notes: `multRows`, `nameComboList`/`nameComboRows` (letter-number combinations), `countRows`, `compoundRows`, `firstAlphaRows`, `dobRows` |
| 4269–5590 | **Name finder**: `loadFinder()` (~4533, loads data/*.json), finder options `F_IDS`, `startClean`, handles/brands (`THEME_ENDS`, `GOOD_ADJ`, `BRAND_NOUNS`…), `candidateChecks`, `score100` (~4810), `coinBeam` (~4954, beam-search coiner of new names), `letterBan` (~5191, the four "against M/B" boxes), `evalSpelling` (~5202), `finderRun` (~5232) |
| 5614–6300 | **Name correction**: `CX_RULES` (same-sound), `CX_SILENT`, `CX_LOOSE`, `CX_NEAR` (v/b, s/sh, o/au, e/ai), `cxOnce`, `cxSayable`, `cxCtx`, `cxEval` (~5720), `cxWithInitials`, `cxAlt` (same digit / closest / other good compounds), `cxSpellings` (~5799), `cxSimilar` (~5868), `cxRun` (~6079), surname suggestions, compare |
| 6300 | test hook `NF` (only with `?nftest` in the URL: `window.NF_TEST` with `run()`, `rvCase()`, `rvCorrect()`) |
| 6331 | **Review & compare**: `rvCase(i)` (seeded random case: community, gender, tone, DOB, first name, surname, target compound), `rvCorrect`, `rvCompute` (~6392, builds the 10/10/10 lists), `rvShow`, votes (localStorage `lpv-review` + db `review/c<i>`), `cmpRun` (~6510, compare table) |
| 6559 | start-up; review-only mode block; db `connect()` |

### How the main features work
- **Name finder** (`finderRun` → `collectItems` → `evalSpelling(s, tails, c)` → ranking): candidate names come from
  `data/directory.json` (filtered by category, gender, tone, community, region, syllables, meaning, popularity),
  plus root-made names per community and coined names (`coinBeam`), each tried in several spellings and with
  middle initials when that helps reach the target compound. A spelling is dropped if it hits a ✕ (unless "show
  flags"), misses the masters, or fails the four letter boxes.
- **Name correction** (`cxRun`): generates respellings with rule tiers (exact same sound first, then loose, then
  near sound changes, final "a" for girls, middle letters), evaluates each with `cxEval` against the target
  (first and/or full compound, exact or same digit), ranks with `cxRank`, and when the target can't be reached
  shows "Same digit as the target", "Closest to the target" and "Other good compounds".
- **Similar names** (`cxSimilar`): directory names that keep some of the old sound (a run of 3 sounds, same opening
  or same ending, or for a short name just its ending; a looser 2-sound match only fills the list), plus
  "re-opened" names (old ending + a start that suits the DOB, e.g. Sheheer → Zohir), plus invented ones from parts
  of the name. Only spellings that pass the start rules survive. Own community first.
- **Review case lists** (`rvCompute`): brand new names fill to 10 in stages (case's tone → any tone → same digit →
  real names on other good compounds → coined last); corrected names fill to 10 (on target → same digit →
  closest → other good compounds, each middle letter tried separately); similar names to 10 (real before
  invented, own community first, loose last). Results are cached per case with a version number (`v: 5`): bump
  it when the list logic changes or old cached lists will show.
- **Life reading: test page only, never on main or the two live pages** (owner's rule, repeated 2026-12-29). It came back
  to main by mistake on 12-19 (7f660f8) and was taken out again on 12-29, with its Report section. The code is on the page
  "Naam Ank Studio (test)" (slug `1dd4f5b9-64bc-442b-a0f1-a251e006bf69`) and in git history (`66feef0`, `lifeReading`/`renderLife`).

## 6. Data and sources

| File | Size | What |
|---|---|---|
| `data/directory.json` | 5.1 MB | **31,532 name records** used by the finder. Each row: `[name, "Sp1|Sp2|…", gender M/F, communities (letters h m s c j b p e i w), style m/c/t, cats (P person, S stage, G gamer, D …), syllables, meaning, source text, people count in India, meaning groups, sacred, IAST, current-use flag, regions]` |
| `data/names-more.json` (+ .js twin) | 4.3 MB | **97,668 spellings with birth counts by gender**: India voter rolls (naampy, 31 states and territories), USA SSA 1880–2017, UK (England & Wales, Scotland, N. Ireland). Columns `spelling, inF, inM, usF, usM, ukF, ukM, recent %, community guess, sound key`. Loaded with the directory; `mergeMore()` adds the spellings families write to each directory name (same sound key, 20+ people, mostly this gender), gives each name `wuse` (babies abroad) and `gshare` (share of people with its spellings who are this gender), and adds names in use that the directory lacked (`more: true`, never used by the review cases). Built by `Divine Names/scripts/build_more_names.py` from `Divine Names/sources/us_ssa/babynames.rda`, `uk_babynames/ukbabynames.rda` (CC0 R packages; ONS/NRS/NISRA under OGL) and two files from https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/WZGJBM (CC0) in `Divine Names/sources/india_rolls/`: `in_rolls_state_year_fn_naampy_x100.csv.gz` (117 MB, 31 states) and `in_rolls_state_year_native_fn_naampy_x10_en.csv.gz` (68 MB). **Machine spellings:** in x100 the 16 states whose rolls are printed in their own script were turned into Latin letters by machine (Sangeeta = "Samgeethaa", Pankaj = "Pamkaj", Mangilal = "Maamgeelaal"). x10_en spells 10 of them as people do (UP, Bihar, MP, Rajasthan, Maharashtra, Jharkhand, Haryana, Uttarakhand, Himachal, Chandigarh) and replaces x100 for them; the other 6 (Gujarat, Odisha, Punjab, Karnataka, Assam, Tripura) only add people to spellings already known, after undoing the machine's habits. India minimum 300 people. **Surnames kept out:** some rolls put the surname in the first-name box (Gupta, Mishra, Thakur, Gaddala); a spelling found at least as often as a surname as a first name in India, rare abroad and not in the directory, is left out (surname counts: `Divine Names/sources/india_surnames/lastname_langs_india.csv`, the open file of instate doi:10.7910/DVN/ZXMVTJ, CC0, covering about a third of the rolls, so its counts are taken three times). First names were always counted on their own; the rolls hold first names only. **Not in any published data:** Tamil Nadu, West Bengal, Chhattisgarh, Ladakh, Lakshadweep (naampy's own v3 with full coverage is private). Telangana may sit inside "andhra" (2017 rolls), not checked. |
| `data/surnames.json` | 0.3 MB | **7,400 Indian surnames.** First 5,899: found 1,500+ times in the full instate table, with regions and top states (`india_surnames.py`; needs the parquet from Hugging Face gojiberries/instate, which now answers "Invalid username or password" without an account, and work/india_clean.json, not in the repo). Then 1,501 more, fifth field `"p"`: found at least 300 times in the open `lastname_langs_india` file (Dataverse doi:10.7910/DVN/ZXMVTJ, CC0, about a third of the rolls), so their count is a lower bound and the app says "Found at least"; no regions. Built by `india_surnames_more.py` (rerun safe): other spellings of a listed surname, machine spellings, one-letter slips of a surname 10x commoner, first names, Southern given names, and two hand-read drop lists are taken out. Surnames found 300 to about 900 times in all India are mostly still missing; the full table would add them. |
| `data/brands.json`, `data/creator.json` | small | words for brand names and creator handles (themes, curated leading words) |
| `data/names-exp.json`, `names-indic.json`, `names-world.json`, `tags.json` (+ .js twins) | ~11 MB | older (4 Dec) data still in the repo but **not loaded by the studio** |
| `Divine Names/` | | the divine-name lists (60 Sahasranāma / Aṣṭottara lists → 13,558 names) with README, master workbook and CSVs; `scripts/` builds everything (`build_directory.py` makes data/directory.json; `india_names.py` reads the voter rolls; `india_surnames.py` and `india_surnames_more.py` build surnames.json; `world_names.py`, `modern.py`, `usage.py` …) |
| `Divine Names/sources/india_rolls/in_rolls_state_year_fn_naampy_x100.csv.gz` | 118 MB (not in zip) | naampy electoral-roll first-name counts (CC0, aggregate). **197,344 distinct first names**, 40,612 with 1,000+ people, 6,862 with 10,000+. Lacks Tamil Nadu, West Bengal, Telangana, Chhattisgarh, Ladakh, Lakshadweep. Columns: state, birth_year, first_name, n_female, n_male, n_third_gender, prop_female |
| `Divine Names/sources/india_surnames/` | 21 MB (not in zip) | instate surname table (Hugging Face gojiberries/instate) |
| `Divine Names/sources/modern/` | 28 MB (not in zip) | UK ONS baby names (2017–2020 xls) and Ontario (Canada) baby names |

**Why the directory is only 31,532 names** when the rolls have 197k: the build drops roll-only names without a
meaning unless they are common (1,000+ people in similarity searches, 10,000+ for the finder), plus junk/OCR
filters. That is the main reason the owner finds the name list too small.

## 7. Testing

- Local server: `python -I -m http.server 8767 --bind 127.0.0.1` in the Numerology folder (or the "studio" entry
  of `.claude/launch.json`), then open `http://localhost:8767/naam-ank-studio.html`.
- `tests/finder-test.html`: the full finder matrix (`runFull()`, 522 cases over many DOBs × genders × communities ×
  categories × masters). Last result 2026-12-07: **503/522** cases give 10+ names at 60+/100 with no ✕; the 19
  failures are 13 brand cases and 6 mostly small-community girls on strict dates. Takes ~10 minutes.
- Review lists: open with `?nftest`, then `NF_TEST.rvCorrect(NF_TEST.rvCase(i))` (after the Review tab has loaded
  the data) to check similar/corrected counts quickly; the full 10/10/10 was checked on 30 cases (similar +
  corrected) and 11 cases (brand new).
- The local preview has no artifact db: ratings then come from the built-in seed copy.

## 8. Environment gotchas (Windows)

- The owner's machine is Windows 11; Git Bash and PowerShell are both used. In Bash heredocs passed to Python,
  `\1` can turn into a control character; write patch scripts to a file and use raw strings, then check with
  `grep -c $'\x01' naam-ank-studio.html` (must be 0).
- Edits were made with small Python "replace exactly once" scripts (assert the old text occurs once).
- When adding finder options, add their ids to `F_IDS` so they are saved and restored.
- Review results are cached (in memory and with the case record); bump the `v:` number in `rvCompute` and the
  `RV[i].sugg.v === n` check together.

## 9. History (from git, newest first)

- 12-29 Placement checked against the 12 class slides (`class-slides-missing/2026-12-13 Placement Theory`, this computer only):
  what each place is checked with matches. The 1st place now keeps its own rules (`placeRel1`; owner: "from the letter at that
  position primarily, except 1 which has other rules"): Moolank and Zodiac in that number's own row, as in First letters; Name
  Number both ways, as in Rajyog 1. Places 2-12 are read from the letter. Open question for the owner: on the whiteboard SWATI's
  1st and 2nd letters (3 and 6) are crossed with a two-way arrow, but read from the letter alone 6 sees 3 as neutral.
- 12-28 Placement theory is read from the letter only (owner, Dec 28: "placement has to be checked from the letter ... Not the other way around"; "Only Placement").
  `placeRel(n, t)` = how the letter's number n sees t in the letter's own row of NAMECH (same, friend, ok = neutral, enemy, unknown).
  Used by `placementList` (Placement tab, Checks, Report, every name feature via `candidateChecks`), `placeStartOk`, and the
  2nd-letter / 9th-letter placement checks in `mustBreak` (fm12, fm2N, fm91) and the score's key letters. Unchanged, still both ways
  (`pairVerdict`): the first-letter start check against Moolank / Bhagyank, Rajyog 1 and Rajyog 2, phone, pairs.
  Example: a 5 letter (E, H, N, X) against Name Number 3 was ✕ (3 sees 5 as enemy), now neutral (5 sees 3 as neutral).
- 12-16 Class 33 (Placement Theory, 13 Dec 2026) added: notes section "PLACEMENT THEORY" in notes-kb.md, a
  "Letter placement theory" panel on the First letters tab and a "Letter placements" group in Checks
  (`PLACE`, `placementList`, `placementRows`, `renderPlacement`). Letters 1-12 of the full name (spaces left out)
  are checked with the Name Numerology compatibility chart, read from the letter only (see 12-28), against the Moolank, the Name Number (full
  name Chaldean, reduced), the Zodiac number or the first letter, as each slide says. "Must" enemy = ✕, "should"
  enemy = !. Also in `candidateChecks`, so every name feature (finder, similar names, name ideas, creative, surname/middle, review) uses it; the Report and Checks show it in full. Owner's words: "Everything / All features". Owner's rule (Dec 16): "1,2, and 9 must not clash. Even if they do, 1 and 2 should not." So in suggestions (finder setting `fPlace`, default `key`) a "must" clash on the 1st, 2nd or 9th letter is ✕ and the name is left out; every other clash only decides the order (0.3 per must, 0.1 per should). Other settings: `key12` (only 1 and 2 hard), `order` (none hard), `strict` (every must is ✕). 63-case test, cases under 10 names at 60+ with no ✕: before placement 28, order 38, key 44, key12 43, strict 60. Good names in total 1546 before, 678 with key; the top names stay real (Gaurav Prasad Sharma, Hetvi Rai, Harun N Khan).
  Class 33 taught none of the 12 missing pairing combinations.

- 12-14 Bigger name list (USA, UK, more India birth counts) merged into the finder; no-meaning names shown from
  1,000 people in the rolls or 500 babies abroad; other-gender spellings dropped (Noah for a girl); popular names
  that break a rule are respelt (same sound, up to two changes, first letter kept) and kept as suggestions
  ("respelt" on the card); plain full names rank well above middle initials; spellings families write rank above
  invented ones. Test (24 cases, every community): popular names with no ✕ and no initial went from a median of
  29 to 102 per case, 7 to 23 of the top 30; middle initials in the top 30 from 23 to 6.

- 12-14 Letter boxes: A and H as the first letter stay allowed.
- 12-09 Name finder: four boxes to leave out names whose 1st or 2nd letter is against the Moolank or Bhagyank.
- 12-07 Review: 10 brand new, 10 similar, 10 corrected names per case; similar names follow the two rules.
- 12-07 Review page keeps every studio tab; "Open" on every name shows its full calculations.
- 12-07 Letter-number combinations on the full name; wider spelling correction (near sounds, middle letters,
  same digit / closest / other good compounds).
- 12-07 Separate "Naam Ank Review" artifact; Review & compare tab with 200 practice cases; compound 22 not
  recommended.
- 12-07 Creator handles and brands only from meaningful parts; finder score out of 100; coiner; test matrix.
- 12-06 Name correction built out: same-sound respellings, silent H, no doubles in first 5 places, dasha in the
  score, targets, middle names, surname respelling and suggestions (5,900 surnames), compare.
- 12-06 Finder switched to names used across India (electoral-roll counts).
- 12-05 Studio redesign (almanac look); finder redesign (one card per name, curated directory, stage/gamer/brand,
  creator handles).
- 12-04 Number selector start page (the decoy gate); first Naam Ank Studio with the tagged name finder data.

## 10. PENDING WORK (the owner's own wishes, newest first)

1. **Biggest possible name collection** (asked 2026-12-14, top priority).
   - Use all 197,344 voter-roll first names (not just the 31.5k that pass the filters), with junk/OCR cleaning.
   - Add US SSA baby names (national file, ~100k names), UK ONS, Canada (Ontario and others), Indian names from
     other online collections (Tamil Nadu, West Bengal, Telangana etc. are missing from the rolls), Indian diaspora
     names, Wiktionary given names.
   - Many more spellings per name.
   - Tag each name with its source/country; keep the Region of India filter; keep community/gender tags where known.
   - Keep page load fast: put the big list in a separate compact file loaded lazily (directory.json is already
     5 MB for 31k names; 300k names in the same format would be ~50 MB).
   - Rule reminder: real names first; meaningful; the 10/10/10 and 60+/100 targets must still hold.
2. **A more creative spelling engine** (asked 2026-12-14): the correction "is not recommending the best possible
   spelling, not thinking creative enough. You sometimes have to add multiple letters". Try adding 2–3 letters at
   once, inserting letters mid-name, combining several changes, then pick the best by score, still keeping the
   same sound and the owner's rules (no doubles in first 5 places, only recognised silent letters, family-looking
   spellings).
3. **Golden rules in the UI/UX** (asked 2026-12-14): show the rules that must never be broken prominently, and
   check every suggestion against them first. **Ask the owner for their exact list of golden rules** (they have not
   given it yet); section 3 above is the best current summary.
4. **Screenshots of the owner's class slides** (asked 2026-12-14): the owner will give the class website; open it
   in a browser, go through each lecture and take screenshots of every slide. The owner signs in themselves;
   never type their password.
5. **Learn from the owner's votes**: read the review db docs `review/c<n>` in the "Naam Ank Review" artifact
   (votes 👍/👎 per suggestion, case verdict good/partly/not good, comments) and adjust the rules.
6. Finder shortfalls: 19/522 matrix cases (mainly brand names, small-community girls on strict dates).
7. The four letter boxes (1st/2nd letter against M/B) currently filter only the Name finder; consider applying
   them to similar names, corrections and the review lists too.
8. Corrections for names that start badly score low because the start is kept; consider offering a "change the
   start" option clearly labelled, since the owner's own rule says a bad start should not be used.

## 11. What is in the zip

| Path | Why |
|---|---|
| `HANDOFF.md` | this file |
| `naam-ank-studio.html` | the whole app (open in a browser through a local server so data/ loads) |
| `index.html`, `js/` | the decoy "Number selector" gate for GitHub Pages |
| `data/directory.json`, `surnames.json`, `brands.json`, `creator.json` | the data the app loads |
| `notes-kb.md` | the owner's course notes (also embedded in the app) |
| `tests/finder-test.html` | the finder test matrix |
| `Divine Names/README.md`, `Divine Names/scripts/` | how the name data is built |
| `letter-pair-vibrations.html`, `Ank Kundali Explorer.html` | earlier standalone tools |

Not included (too big or private): the raw sources (voter rolls 118 MB, surnames 21 MB, UK/Canada registers,
divine-name source texts), the old unused data files, the saved people list (private), the owner's db contents
(ratings and review votes live in the claude.ai artifact databases).

## 2026-12-19 round (owner's voice list)
- Neutral is acceptable everywhere: Rajyog 1 neutral = "weak · acceptable" (row s "ok", 5 of 8 points, not a deal-breaker);
  Rajyog 2 neutral = ok; only enemies are red (Rajyog 1 enemy = deal-breaker, Rajyog 2 enemy = bad row).
- Raj Yoga tab: the seven Raj Yogas first (`.rylist`), numbers/pyramids and full detail folded; the Overpowered numbers
  field (`overIn`) moved here from the person card, with the Lakshmi Ank override.
- Summary cards in reading order with a Name score card (`nameScoreNow()`); "Notes flags" → "Issues in the name";
  tab "Notes checks" → "All checks"; grid legend uses 0, not 5.
- Finder: "Rules that must hold" step (`mustRules`, `mustBreak`, ids `fm*`), saved with the finder settings.
- The Report has the name score, Raj Yogas formed and only major (✕) name issues. (The Life reading added here was taken out on 12-29.)
- Correction: "Possible surnames" (`cxSurs`), spelling options folded.
- Saved charts as chips under the person card (`renderSavedFront`, `openSaved`); digits-only dates (05041990,
  0504 1990) and a Calendar picker (`dobPick`).
- Hindi: `applyLang` walks every text node, exact phrases from `HI`, phrase patterns `HI_PAT`, and numerology terms
  `HI_TERMS` inside any sentence; a MutationObserver keeps redrawn content in Hindi. Long notes stay English with the
  terms in Hindi; the business-type list is still English.
- 12-19 Corporate class: "Company name" tab (`renderCompany`, rules in notes-kb.md "CORPORATE NUMEROLOGY"; no score, personal
  rules do not apply; Pvt. Ltd. left out). The brand option of the Name finder still uses the personal-name rules.
  `nameGraph` (Graph Theory, Chaldean values) is in Placement and Company name, shown only, not scored. Dasha tab: Previous /
  Now / Next buttons. `dashaPeriods` now always reaches 5 years past the age, which the score's "next 5 years" needs.
- 12-19 Compound colours depend on the master number (`nameCp` / `baseCp`); date of birth written out under its box.
