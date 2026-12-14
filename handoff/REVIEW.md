# Naam Ank Studio: test review, Dec 14 2026

How this was tested: every tab with six people, the finder in all five modes (baby, stage, gamer, creator, brand,
pen) with different surnames, communities, genders and master numbers, the correction with about 40 names, the new
name ideas button, compare, review cases, notes search, the person card and saved people. Bugs that were clear were
fixed on the test branch (`claude/project-thread-m3yezp`) and are on the test page only. Bigger changes are listed
as proposals for you to approve.

**Fixed** = done on the test page. **Proposal** = waits for your yes.

63 points in all: 43 fixed, 20 proposals.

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
16. **Proposal.** Pen mode labels Uma "of Umme", but Umme is a different name. How to improve: link only spellings of the same name.
17. **Proposal.** Creator mode shows only one handle made from the person's own name. How to improve: always show three name-based handles first (name plus a niche word), the way most real channels are named.
18. **Fixed.** A surname that was not on the list (Mehrotra) got no community filter, and the search took 39 seconds. Mehrotra, Bhalla, Chawla, Khurana, Gulati, Batra, Sachdeva and other Punjabi surnames are now known. Still worth doing: guess from a surname's ending for the rest.
19. **Proposal.** The baby finder takes 12 to 39 seconds on some searches. How to improve: show the first names as soon as they are found, and work out name totals ahead of time.
20. **Proposal.** Iyer babies still see Rayhan and Yazan (names both Hindu and Muslim families use). How to improve: rank names mainly used by the surname's community first.
21. **Proposal.** The finder has about 28 inputs on one screen. How to improve: keep date, gender, surname and "for" on top, and put the rest under "More options".
22. **Proposal.** Some names carry the wrong gender in the data (Harbans, Harabas, Meharaj marked girl; Architaa marked boy). How to improve: re-check names where the rolls split between boys and girls.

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
36. **Proposal.** Review case Tayappa Reddy marks Ajav and Ayjna as "real name" with no meaning. Changed spellings now say so ("a changed spelling of Tukaram"), but these few are in the name lists. How to improve: call a name real only when many people use it or it has a meaning.
37. **Proposal.** Other surnames show region data that looks wrong (Saikia, an Assamese surname, "most in UP, MP"). How to improve: re-check the region source before showing it.
38. **Fixed.** Other surnames included tribal surnames (Lakra, Barla) and odd short ones (Rav, War). These are now left out.
39. **Proposal.** Stage names miss the methods real artists use: middle name alone, an anagram of the name, the mother's surname, a nickname. How to improve: add these as stage-name ideas.
40. **Proposal.** Gamer tags ignore platform limits (Xbox 12 letters, PlayStation 16). How to improve: a platform choice that filters by length.
41. **Fixed.** Correction added North Indian middle names to Tamil and Malayali names (Venkatesa Deep Iyer, Venkathesa Veer Iyer) and middle names that repeat the first name (Harprit Preet Singh). Neither happens now.
42. **Fixed.** Name ideas gave a Sikh name a South Indian stage surname (Preet Pillai, Harpreet Varma), respellings with three changes (Sraiyaa for Shreya), and Hindu similar names first for Harpreet. A Sikh name now gets a Punjabi surname (Harpreet Khanna), respellings stay close, and Sikh names come first (Harvir, Harpal, Harsimran).

## Compare and review

43. **Fixed.** "nih@rika" was silently changed to Nihrika. The result now says symbols were left out, and for which name.
44. **Fixed.** A "name" of 60 A's scored 100 out of 100 with three ticks. Text that doesn't look like a name is now left out, and the result says so.
45. **Fixed.** A target of "abc" was silently ignored. The result now says it was left out and why.
46. **Proposal.** The sound score adds up per letter, so long names win (up to +87). How to improve: average it per letter so names of different length compare fairly.
47. **Fixed.** An empty date in compare quietly used the person card's date. The result now says which date it used.

## Reading tabs

48. **Proposal.** Dasha uses Pythagorean letter values (A, J, S = 1) while every compound in the app is Chaldean, and it does not say so. How to improve: check this against your notes, then label it or switch it to Chaldean.
49. **Proposal.** Dasha and the Life reading give health predictions ("possibility of surgery"). How to improve: soften or remove health lines, since a client may take them as medical advice.
50. **Fixed.** Kundali's heading "Raj Yoga (first level)" followed by "no Raj Yoga" read as a contradiction. It is now "Raj Yoga check (first level)".
51. **Proposal.** The Kundali page is dense. How to improve: one summary line first, details folded below.
52. **Proposal.** First letters, Sounds and Checks repeat the same first-letter checks. How to improve: keep them in one place.
53. **Proposal.** There are 14 tabs. How to improve: group them into four (Person, Find a name, Fix a name, Notes).

## Notes

54. **Fixed.** Notes search missed spellings (Mulank and Moolank, Rajyoga and Raj Yog, Kundli and Kundali). They now match.
55. **Fixed.** Searching in Hindi (गुरु) found nothing. Common Hindi words (गुरु, शनि, मूलांक, दशा, कुंडली, राज योग, the planets, marriage, money, health) now find the English notes.

## Person card and saved people

56. **Fixed.** A date typed as eight digits (02122000) was refused. It is now accepted.
57. **Fixed.** Removing a saved person could not be undone. There is now an Undo.
58. **Fixed.** A birth year of 1890 was accepted (age 136) with no warning. The person card now says the person would be over 110 and to check the year. Future dates were already refused.
59. **Proposal.** Saved people live only in this browser and are lost if its data is cleared. How to improve: export and import a file.
60. **Proposal.** There is no printable client report. How to improve: a one-page report with the name, numbers and chosen name.

## Site, data and look

61. **Fixed.** Typos: "Piyanshu" in three places and "1 sections match".
62. **Proposal.** The GitHub site's front page (index.html) is an older, unrelated "Number selector", not the studio. How to improve: make the studio the front page (this touches main, so it waits for your yes).
63. **Proposal.** The data is 48 MB, slow on a phone, and the app has no Hindi option or privacy line. How to improve: load data in parts, add a Hindi switch for labels and readings, and one line saying nothing leaves the device. I could not take phone screenshots here, so a check on a real phone is still needed.

## Similar sites and what they do better

I looked at these without signing up for anything.

- **KundliGPT name numerology** (kundligpt.com): a Hindi switch, a clear "harmony" verdict between name and date, and a line saying no data is stored. Worth copying: the Hindi switch and the privacy line.
- **DivineAPI name correction** (divineapi.com): gives an alignment percentage, says plainly when a name is "already aligned", and lists suggested names in English and Hindi. Worth copying: a one-line verdict at the top ("your name already suits your date").
- **AstroTalk name numerology** (astrotalk.com): lets you pick Chaldean, Pythagorean or other systems, and adds lucky colour, days and mantras. Worth copying: naming the system used (see point 48).
- **MomJunction numerology** (momjunction.com): splits results into life path, destiny, soul and personality numbers in plain cards. Simpler to read than our Kundali page.
- **Find Your Fate** (findyourfate.com): paid; asks for gender, birth time and place. Shows that asking gender up front is normal.
- **Astro Arun Pandit** (astroarunpandit.com): asks for gender before name suggestions too.
- **Gamertag.net** (tried with "Niharika"): puts the name between random words (NiharikaValkyrie, KeyNiharika), filters by platform length (Xbox, PlayStation), gender and name origin, gives "the X" titles, and has a username availability check. Worth copying: platform length filter and name-plus-word handles (points 17 and 40). Ours already does better on meaning and numbers.
- **MasterClass on stage names** (masterclass.com): the usual ways artists pick a stage name: middle name alone, an anagram, a parent's surname, a homage, a nickname (point 39).

None of these does what Naam Ank Studio does in one place: respell a name by sound to land on a target compound while checking every rule from your notes. That stays our strength.
