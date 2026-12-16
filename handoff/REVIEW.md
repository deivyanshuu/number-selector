# Naam Ank Studio: test review, Dec 14 2026

How this was tested: every tab with six people, the finder in all five modes (baby, stage, gamer, creator, brand,
pen) with different surnames, communities, genders and master numbers, the correction with about 40 names, the new
name ideas button, compare, review cases, notes search, the person card and saved people. Bugs that were clear were
fixed on the test branch (`claude/project-thread-m3yezp`) and are on the test page only. Bigger changes are listed
as proposals for you to approve.

**Fixed** = done on the test page. **Partly fixed** = done, with the part that could not be done well named. Nothing here is live yet.

85 points in all: 77 fixed, 4 partly fixed (19, 39, 63 and 78), 3 decided by you with no change (48, 49 and 62) and one check with no fault. Points 64 to 84 come from a second, longer pass (below).

## Name finder

1. **Fixed.** Names ignored gender in correction and similar names (a girl named Niharika was offered Venkat). There is now a gender choice, and every suggestion respects it.
2. **Fixed.** The finder's gender did not follow the typed name (Gurpreet Kaur was treated as a boy). It now reads Kaur, Devi, Kumari as girl and Kumar, Singh as boy, unless you pick.
3. **Fixed.** Baby names ignored the surname's community (Khan got Hindu names). Khan now gets Muslim names, Iyer Hindu names, Dsouza Christian names. Your own community pick still wins. Khan also went from about 20 seconds to 3.
4. **Fixed.** Gamer mode showed a page of look-alike invented tags (all ending in "zar"). Now at most two per ending, and they rank below real words.
5. **Fixed.** Girls were offered gamer endings like King, God and Boss. Girls now get Queen instead.
6. **Fixed.** Names with unkind meanings ("bad, dangerous") could rank high. They now rank last.
7. **Fixed.** Stage and pen surnames came from another community (Zeba Verma, Zoya Pillai) and girls got Singh or Kumar. The surname now matches the first name's community (Zeba Hussain).
8. **Fixed.** Small spelling changes could leave an ending nobody can say (Yajwa became Yajw). Those are dropped.
9. **Fixed.** A spelling that turns Ch into C (Caran for Charan) ranked high. It now ranks well below the real name.
10. **Fixed.** Parsi baby, master 41: invented names (Gizarang, Yizush, Jizush) outranked the one real Parsi name that fits (Kaikhushru). Real names now always come before invented ones. Still worth adding: a line that says how few real names fit and which master numbers give more.
11. **Fixed.** Gamer mode offered dictionary words nobody would use as a tag (Anjiga, "name of a demon"; Upayam, "a ladle"; Anuplal, "from anupa + lala"). Those are now left out. Still worth doing: a short hand-picked list of strong, easy gamer words.
12. **Fixed.** Yamaraja (god of death) was offered as a girl's gamer tag, and Hira, marked as a boy's name, too. Girls no longer get Raja, King, God or Lord words, and the base name must be of the chosen gender.
13. **Fixed.** Brand and handle names could include trademarks (Twitchz9, Jira Bazaar). Handles and brands with big brand names (Twitch, YouTube, Jira, Netflix and others) are now left out.
14. **Fixed.** Brand respellings could look like typos (Heritaage). A doubled vowel added inside a brand word is now left out.
15. **Fixed.** Pen mode used a community name as a surname (Devika Banjara). Community and tribe names are now left out of stage, pen and other surnames.
16. **Fixed (Dec 14, round 3).** Pen mode labels Uma "of Umme", but Umme is a different name. How to improve: link only spellings of the same name. Done: a spelling that swaps the closing a for e or i (Umme and Uma, Rania and Rani) now leaves the entry and stands as its own name, without the other name's meaning.
17. **Fixed (Dec 14, round 3).** Creator mode shows only one handle made from the person's own name. How to improve: always show three name-based handles first (name plus a niche word), the way most real channels are named. Done: with your name or nickname given, three handles made from it come first (name plus a word for the niche, such as RiyaCooks, CookWithRiya). They still have to pass the start-letter checks, so a name whose first letters clash gets none.
18. **Fixed.** A surname that was not on the list (Mehrotra) got no community filter, and the search took 39 seconds. Mehrotra, Bhalla, Chawla, Khurana, Gulati, Batra, Sachdeva and other Punjabi surnames are now known. Still worth doing: guess from a surname's ending for the rest.
19. **Partly fixed (Dec 14, round 3).** The baby finder takes 12 to 39 seconds on some searches. How to improve: show the first names as soon as they are found, and work out name totals ahead of time. Done in part: the best names found so far appear after about 1.5 seconds, with "still checking", and the full list replaces them at the end. Working out name totals ahead of time is not done; it would need a much larger data file.
20. **Fixed (Dec 14, round 3).** Iyer babies still see Rayhan and Yazan (names both Hindu and Muslim families use). How to improve: rank names mainly used by the surname's community first. Done: names used mainly by the surname's own community come first, and names other communities use sit under a line "Names other communities use" (point 84). An Iyer boy now sees Yazan 17th, not near the top.
21. **Fixed (Dec 14, round 3).** The finder has about 28 inputs on one screen. How to improve: keep date, gender, surname and "for" on top, and put the rest under "More options". Done: the finder shows what the name is for, gender, community and surname; style, region, length, meaning, start and contains letters, and the extra checkboxes sit under "More options". Community stays on top because it changes the names the most. The fold opens by itself when one of its choices is set.
22. **Fixed (Dec 14, round 3).** Some names carry the wrong gender in the data (Harbans, Harabas, Meharaj marked girl; Architaa marked boy). How to improve: re-check names where the rolls split between boys and girls. Done: a spelling with a girl's ending (-ita, -ika, -wati, -devi …) is taken off a boy's name and the other way round, and a rolls-only name with the wrong ending moves to the right gender. Harbans, Harabas and Meharaj are now boys; Archit no longer carries Archita.

23. **Fixed.** Pen and stage names ignored the family's community (Niharika Sharma got Zunaira and Nusrat as pen names). They now start from the surname's community, like baby names. Your own community pick still wins.
24. **Fixed.** A Punjabi surname like Gill showed Hindu names first (Gaurav Narayan Gill). Names of the surname's own community now rank a little higher (Sarabjit Gill first).
25. **Fixed.** A Jain family got Muslim baby names (Zubair Jain). Jain is now a known surname, so Jain and Hindu names show, Jain names a little higher (Rishabh).
## Correction and name ideas

26. **Fixed.** One button now gives a stage name, gamer tag, creator handle, short forms and names hidden in the name (Priyanshu: Anshu, Anshul), and real similar names, all for the chosen gender.
27. **Fixed.** Mohammed got only one spelling. Correction now also tries the spellings families already write (Muhammad, Mohamed).
28. **Fixed.** The heading said "better spelling" when the top results kept the first name and added a middle name. The heading now says so, and counts read "1 spelling", not "1 spellings".
29. **Fixed.** A one-letter name or a name typed in Hindi letters gave a blank result. There is now a clear message, and three-letter pieces are taken only from the start or end of a name.
30. **Fixed.** Other surnames offered titles as surnames (Bhai, Devi, Begum) and surnames of another faith (Zoya Ali got Prabhakaran). Zoya now gets Rahman, Baig or Siddiqui.
31. **Fixed.** Jaspreet was respelt Jaspreeth. The "th" ending is a South Indian habit, not a Punjabi one. The th and ph habits now apply only to names Hindu families give.
32. **Fixed.** Christopher was respelt Christhopher, and Irfan Irphan. Those habits are now skipped for Sikh, Muslim, Christian and Western names, in the first name and the middle name.
33. **Fixed.** Target 99 was accepted with no warning, though no name of that length can reach it. The result now says a first name of about that length can't reach it.
34. **Fixed.** A compound the notes don't cover said only "Not in your notes". It now also says what the number adds up to.
35. **Fixed.** "Real names that sound like it" in name ideas included invented names (Peya and Heya for Zoya) and names from another community (Kaviraaj Dsouza). It now shows only real names from the family's community. The separate Similar names list still shows invented ones, marked as invented, after the real ones.
36. **Fixed (Dec 14, round 3).** Review case Tayappa Reddy marks Ajav and Ayjna as "real name" with no meaning. Changed spellings now say so ("a changed spelling of Tukaram"), but these few are in the name lists. How to improve: call a name real only when many people use it or it has a meaning. Done: a review case says "real name" only when the name has a meaning, is hand-made or is used by 1,000 or more people; otherwise it says "in the name lists, rarely used".
37. **Fixed (Dec 14, round 3).** Other surnames show region data that looks wrong (Saikia, an Assamese surname, "most in UP, MP"). How to improve: re-check the region source before showing it. Done: the region for about 30 surnames with a clear home (Saikia, Gogoi, Kalita and Barua in Assam; Naidu, Gowda, Hegde, Shetty, Iyer, Iyengar, Jadeja, Mukherjee, Banerjee, Chatterjee, Bhutia and others) is set by hand over the source data.
38. **Fixed.** Other surnames included tribal surnames (Lakra, Barla) and odd short ones (Rav, War). These are now left out.
39. **Partly fixed (Dec 14, round 3).** Stage names miss the methods real artists use: middle name alone, an anagram of the name, the mother's surname, a nickname. How to improve: add these as stage-name ideas. Done in part: name ideas now add the middle name alone as a stage name (not Kumar, Devi and the like) and anagrams of the name that are real, well-used names (Mira gives Iram). The mother's surname is not done: the app has no field for it.
40. **Fixed (Dec 14, round 3).** Gamer tags ignore platform limits (Xbox 12 letters, PlayStation 16). How to improve: a platform choice that filters by length. Done: in gamer mode a Platform choice (Xbox 12, PlayStation 16, Instagram and X 15, Steam and Discord 32 letters) drops longer tags.
41. **Fixed.** Correction added North Indian middle names to Tamil and Malayali names (Venkatesa Deep Iyer, Venkathesa Veer Iyer) and middle names that repeat the first name (Harprit Preet Singh). Neither happens now.
42. **Fixed.** Name ideas gave a Sikh name a South Indian stage surname (Preet Pillai, Harpreet Varma), respellings with three changes (Sraiyaa for Shreya), and Hindu similar names first for Harpreet. A Sikh name now gets a Punjabi surname (Harpreet Khanna), respellings stay close, and Sikh names come first (Harvir, Harpal, Harsimran).

## Compare and review

43. **Fixed.** "nih@rika" was silently changed to Nihrika. The result now says symbols were left out, and for which name.
44. **Fixed.** A "name" of 60 A's scored 100 out of 100 with three ticks. Text that doesn't look like a name is now left out, and the result says so.
45. **Fixed.** A target of "abc" was silently ignored. The result now says it was left out and why.
46. **Fixed (Dec 14, round 3).** The sound score adds up per letter, so long names win (up to +87). How to improve: average it per letter so names of different length compare fairly. Done: the finder ranks by the sound score per pair of letters, and the checks row shows both ("+12, +0.8 a pair"), so long names no longer win just by length.
47. **Fixed.** An empty date in compare quietly used the person card's date. The result now says which date it used.

## Reading tabs

48. **Decided (Dec 14).** Dasha uses Pythagorean letter values (A, J, S = 1) while every compound in the app is Chaldean. Your answer: Dasha stays Pythagorean, as taught. No change.
49. **Decided (Dec 14).** Dasha and the Life reading give health predictions ("possibility of surgery"). Your answer: keep these lines as they are; they belong to the beta. No change.
50. **Fixed.** Kundali's heading "Raj Yoga (first level)" followed by "no Raj Yoga" read as a contradiction. It is now "Raj Yoga check (first level)".
51. **Fixed (Dec 14, round 3).** The Kundali page is dense. How to improve: one summary line first, details folded below. Done: the Kundali page opens with one line ("Moolank 4, Bhagyank 8 · no Raj Yoga · 6 of 9 numbers, missing 5, 6, 7."), then the grid and facts; combinations, lines, strength, karmic numbers and zodiac sit under "Full reading", which remembers if you leave it open.
52. **Fixed (Dec 14, round 3).** First letters, Sounds and Checks repeat the same first-letter checks. How to improve: keep them in one place. Done: the full first-letter checks live only in First letters. Sounds shows one line when the start of the name has a ✕ or !, with a link to First letters; Checks keeps the verdict lines (so the ✕ count is the same) with "Details in First letters".
53. **Fixed (Dec 14, round 3).** There are 14 tabs. How to improve: group them into four (Person, Find a name, Fix a name, Notes). Done: four buttons (Person, Find a name, Fix a name, Notes) each show their own tabs, and each group reopens the tab you last used in it.

## Notes

54. **Fixed.** Notes search missed spellings (Mulank and Moolank, Rajyoga and Raj Yog, Kundli and Kundali). They now match.
55. **Fixed.** Searching in Hindi (गुरु) found nothing. Common Hindi words (गुरु, शनि, मूलांक, दशा, कुंडली, राज योग, the planets, marriage, money, health) now find the English notes.

## Person card and saved people

56. **Fixed.** A date typed as eight digits (02122000) was refused. It is now accepted.
57. **Fixed.** Removing a saved person could not be undone. There is now an Undo.
58. **Fixed.** A birth year of 1890 was accepted (age 136) with no warning. The person card now says the person would be over 110 and to check the year. Future dates were already refused.
59. **Fixed (Dec 14, round 3).** Saved people live only in this browser and are lost if its data is cleared. How to improve: export and import a file. Done: the Saved tab has "Download the list" (a small file) and "Add people from a file", which adds new people and skips those already saved. Download inside the claude.ai page depends on the browser, so check it on your phone.
60. **Fixed (Dec 14, round 3).** There is no printable client report. How to improve: a one-page report with the name, numbers and chosen name. Done: a Report button next to Save person opens one page: the name, date of birth, Moolank, Bhagyank, compounds with their names, phone compound, running dasha, the Kundali grid and its summary line, the three start checks and every ✕ and ! from the notes (✕ first). Print prints only that page. Whether Print works inside the claude.ai page depends on the browser; the page can be read on screen either way.

## Site, data and look

61. **Fixed.** Typos: "Piyanshu" in three places and "1 sections match".
62. **Decided (Dec 14).** The GitHub site's front page (index.html) is the older "Number selector", not the studio. Your answer: the front page stays as it is. No change.
63. **Partly fixed (Dec 14, round 3).** The data is 48 MB, slow on a phone, and the app has no Hindi option or privacy line. How to improve: load data in parts, add a Hindi switch for labels and readings, and one line saying nothing leaves the device. I could not take phone screenshots here, so a check on a real phone is still needed. Done in part: a हिन्दी / English button switches the tab names, field labels, headings and main buttons; the readings and notes stay in English, because the course notes are in English and a machine translation of them would not be reliable. One line under the title says the names, dates and phone numbers are not sent anywhere (they stay in the browser and, on claude.ai, in your own account). The data files are now all asked for at once, so a phone waits for the largest file, not the sum, and nothing loads until you open the finder or similar names. Splitting the data files further is not done. A check on a real phone is still needed.

## Second pass: every start letter, every target, gender on every path

This pass ran the finder for every start letter A to Z, both genders and several dates of 2000 (Sharma and Khan
families), the correction with full-name targets from 19 to 64, the name ideas button for girls, boys and names that
fit both, similar names over all 366 dates of 2000, and odd ways of typing a name or a date.

64. **Fixed.** The name lists gave some boys' names a girl's spelling (Ankit listed Ankita), so Kiran as a boy was offered "Ankitha" and Ankita counted as a boy's name too. How it was fixed: when the lists load, a spelling that is another gender's own name leaves the name.
65. **Fixed.** A similar name for a boy could be respelt into a girl's name by sound (Ankit → Ankitaa). Respellings are now checked by sound against the other gender's names.
66. **Fixed.** "Simr" was offered as a name inside Simran (a cut-off entry in the rolls), with Simr Kaur and SimrGaming. Pieces that end in a consonant plus r, l, v or w are left out.
67. **Fixed.** Everyday words came up as names: Kirana (a grocery shop) for Simran, Purana (old) for Kiran, Barfi for a Muslim girl. These words are now left out of the finder, similar names and ideas.
68. **Fixed.** Simran Kaur got "Simranjith". For Sikh, Muslim and Christian families a th spelling is left out when the t spelling exists (Simranjit).
69. **Fixed.** A silent H was added to any name starting with R: Rahul became "Hrahula" and "Rhahula", ranked first. It is now added only where families write it (Hrithik, Hrishi, Hridaya, Rhea).
70. **Fixed.** In the finder, "Starts with H" showed Rishikesh (Hrishikesh respelt without its H). Every spelling and respelling now has to start with the chosen letter.
71. **Fixed.** Two-letter names came up (Ve for a Muslim boy, Bi as a respelling). They are left out unless the name is on the hand-made lists.
72. **Fixed.** Made-up names could fill a whole list: a Muslim boy born 7 Feb 2000 with "Starts with N" got 20 coined names (Nusariq, Nukibid) and no real one. When real names are found, coined ones now take at most eight places. When none is real, a note says all of them are made up and that clearing "Starts with" brings real names.
73. **Fixed.** With a target no spelling can reach (Rahul Verma, full name 19), the heading said "spellings that reach or come closest to 19" over cards at 52 and 56. It now says no spelling reaches it and the cards are the best by your notes.
74. **Fixed.** "Dr. Asha Rao" took Dr as the first name, "Asha Rao Jr." took Jr. as the surname, and "Ásha" lost its first letter. Titles (Dr, Mr, Mrs, Smt, Prof) and Jr. or III are now left out of the numbers, and accented letters count as plain ones.
75. **Fixed (Dec 14, round 3).** Alex as a girl gets only invented similar names (Helex, Deleksh, Pulex, which is the Latin name of the flea). The lists have few Western girls' names that start with a letter that suits this date. How to improve: say "no real names fit" and suggest a Western list, or allow one start that suits the Bhagyank only. Done: when only invented names are close to the name, a note says so and lists up to 6 real names close to it, whatever their first letter, so you can see what exists.
76. **Fixed (Dec 14, round 3).** Gamer mode for a girl picks dictionary names with odd meanings (Gambhira "a hiccup", Rambha "the plantain") and made-up words (Barzar, Gravgon). How to improve: build gamer tags from the person's own name first, as the name ideas button now does, and use only names with everyday meanings. Done: gamer mode adds the person's own name and a short form of it as tags, keeps only names that are hand-made or used by 1,000 or more people, and drops names whose meaning is a plant, animal, body part or the like (a hiccup, the plantain).
77. **Fixed (Dec 14, round 3).** Hand-made sound spellings beat the usual one for Western and some Hindu names: Aima for Emma, Sare for Sara, Raia for Rhea, Raikha for Rekha. How to improve: for Western names show only the first two spellings; keep the sound spellings for the correction tab. Done: Western names keep only their first two spellings, and the e to ai change (Aima for Emma, Raikha for Rekha) is no longer made.
78. **Partly fixed (Dec 14, round 3).** Stage name and pen name give exactly the same list. How to improve: pen names lean to initials and two-word literary names (R. K. Narayan style), stage names to short ones of two syllables. Done in part: stage names lean to short names of one or two syllables, pen names to names of three or more syllables with a meaning, so the two lists now differ. Initials-style pen names (R. K. Narayan) are not built.
79. **Fixed (Dec 14, round 3).** Some lists are mostly noise from the voter rolls: a Muslim girl with "Starts with B" gets Bahidan, Babi, Bambi and Badibi, each with ✕. How to improve: names from the rolls without a meaning need a higher count of people to be shown. Done: a name from the rolls with no meaning needs 10,000 people (or 5,000 abroad) to be suggested to a baby, and nicknames such as Babi, Bambi, Babu, Pappu and Munni are left out.
80. **Fixed (Dec 14, round 3).** "Asha-Rao" is read as one first name, AshaRao. How to improve: treat a hyphen between two capitalised words as a double surname. Done: "Asha-Rao" is read as Asha with the surname Rao, and a hyphenated surname is kept as typed.
81. **Fixed.** When nothing started with the chosen letter (X for a Khan family), the summary read "0 names suggested out of 0". It now says "no name starts with X for these choices".
82. **Fixed.** A Hindu girl with "Starts with Q" got Qiara (for Kiara) and Qirat (for Kirat), spellings from the lists. A Q spelling is now shown only for Muslim and Arabic names (Qasim, Qamar), or when the name itself starts with Q.
83. **Checked, no fault.** Similar names over all 366 dates of 2000 for Niharika Sharma and Ayesha Khan (girls) and Rahul Verma (boy): 24,593 suggestions, none starts with a letter that clashes with the Moolank, and no boy got a girl's name. Two names counted as mostly boys' names reached the girls: Kaushaar for Ayesha (113 dates) and Harsimran for Niharika (28 dates). Both are used for girls too, so the lists only need a check there.
84. **Fixed (Dec 14, round 3).** "Suggest similar names" fills its list with other communities' names when few of the family's own fit: Ayesha Khan gets Yashasvi, Hemishaa and Kavisha on more than 150 dates, Niharika Sharma gets Nusharat and Veronika, and Rahul Verma gets Enamul and Nurul. The name ideas button already keeps to the family's community. How to improve: do the same in "Suggest similar names", or put other communities' names under a line that says so. Done: similar names from the family's own community come first; names other communities use sit under a line "Names other communities use", and a name that belongs to another major community ranks lower.

85. **Fixed (Dec 14, round 3).** You asked for a group of names both girls and boys use. Gender now has four choices: Boy, Girl, Unisex and Either. Unisex shows only names given to both, such as Kiran, Jyoti, Harpreet, Navneet, Harsimran, Kausar, Jordan, Taylor, Riley, Morgan and Alex. A name counts as unisex when it is on that hand-made list, or when the lists have it for both genders and at least a quarter of the people with that spelling are the smaller gender. Boy and Girl lists also show these names, marked "Boy or girl", and each shows once.

## Similar sites and what they do better

I looked at these without signing up for anything.

- **KundliGPT name numerology** (kundligpt.com): a Hindi switch, a clear "harmony" verdict between name and date, and a line saying no data is stored. Worth copying: the Hindi switch and the privacy line.
- **DivineAPI name correction** (divineapi.com): gives an alignment percentage, says plainly when a name is "already aligned", and lists suggested names in English and Hindi. Worth copying: a one-line verdict at the top ("your name already suits your date").
- **AstroTalk name numerology** (astrotalk.com): lets you pick Chaldean, Pythagorean or other systems, and adds lucky colour, days and mantras. Worth copying: naming the system used (point 48: you chose to keep Dasha Pythagorean).
- **MomJunction numerology** (momjunction.com): splits results into life path, destiny, soul and personality numbers in plain cards. Simpler to read than our Kundali page.
- **Find Your Fate** (findyourfate.com): paid; asks for gender, birth time and place. Shows that asking gender up front is normal.
- **Astro Arun Pandit** (astroarunpandit.com): asks for gender before name suggestions too.
- **Gamertag.net** (tried with "Niharika"): puts the name between random words (NiharikaValkyrie, KeyNiharika), filters by platform length (Xbox, PlayStation), gender and name origin, gives "the X" titles, and has a username availability check. Worth copying: platform length filter and name-plus-word handles (points 17 and 40). Ours already does better on meaning and numbers.
- **MasterClass on stage names** (masterclass.com): the usual ways artists pick a stage name: middle name alone, an anagram, a parent's surname, a homage, a nickname (point 39).

None of these does what Naam Ank Studio does in one place: respell a name by sound to land on a target compound while checking every rule from your notes. That stays our strength.
