"""Proper names in Monier-Williams: which headwords are names of gods, people, celestial beings,
rivers, mountains, stars, rāgas and so on, and which are only names of books, places or peoples.

classify(sense_gloss, refs) -> (category, target) where category is one of
  epithet   : a name of a god or goddess (target = the deity, e.g. "Śiva")
  person    : a man or woman of the epics, Purāṇas, history (target = man/woman/king/sage ...)
  being     : celestial or other beings: Gandharva, Apsaras, Nāga, Yakṣa, Asura, Rākṣasa ...
  nature    : river, mountain, lake, forest, star, Nakṣatra, planet, tree
  music     : rāga / rāgiṇī; metre (poetic metre)
  skip      : works, places, peoples, rites, plants, schools ...
"""
import re

DEITIES = ["Śiva", "Viṣṇu", "Durgā", "Kṛṣṇa", "Indra", "Brahmā", "Agni", "Skanda", "Gaṇeśa", "Rudra", "Yama",
           "Varuṇa", "Lakṣmī", "Sarasvatī", "Pārvatī", "Kubera", "Garuḍa", "Bṛhas-pati", "Bala-rāma", "Kārttikeya",
           "Kāma-deva", "Kāma", "Rāma", "Arjuna", "Hanumat", "Yudhiṣṭhira", "Rāhu", "Gaṅgā", "Ganges", "Agastya",
           "Vyāsa", "Prajā-pati", "Viṣṇu-Kṛṣṇa", "Rāvaṇa", "Umā", "Sītā", "Soma", "Sūrya", "Vāyu", "Nārāyaṇa", "Hari",
           "Bhīma", "Karṇa", "Bhīṣma", "Droṇa", "Rādhā", "Aditi", "Dakṣa", "Vasu-deva", "Devakī", "Kaśyapa",
           "Vasiṣṭha", "Viśvā-mitra", "Nārada", "Paraśu-rāma", "Nara", "Pūṣan", "Savitṛ", "Tvaṣṭṛ", "Mitra",
           "Aryaman", "Bhaga", "Uṣas", "Rati", "Śacī", "Indrāṇī", "Svāhā", "Svadhā", "Gāyatrī", "Sāvitrī", "Lalitā",
           "Kālī", "Cāmuṇḍā", "Caṇḍikā", "Caṇḍī", "Bhavānī", "Annapūrṇā", "Tārā", "Buddha", "Gautama", "Śākya-muni",
           "Mahā-vīra", "Vardhamāna", "Pārśva", "Ṛṣabha", "Jina", "Kumāra", "Gaurī", "Devī", "Bhairava", "Nandin",
           "Manu", "Vivasvat", "Sun", "sun", "moon", "the sun", "the moon", "Moon", "Ṛṣabha-deva", "Bhṛgu", "Atri",
           "Aṅgiras", "Pulastya", "Marīci", "Kṛttikās", "Lakṣmaṇa", "Bharata", "Śatru-ghna", "Hanumān", "Sugrīva",
           "Vibhīṣaṇa", "Prahlāda", "Dhruva", "Bali", "Śukra", "Uśanas", "Budha", "Śani", "Śanaiś-cara", "Ketu",
           "Maṅgala", "Aṅgāraka", "Bṛhaspati", "Dattātreya", "Kapila", "Pradyumna", "Aniruddha", "Saṃkarṣaṇa",
           "Vāsu-deva", "Vāsudeva", "Mahā-deva", "Mahādeva", "Īśvara", "Bhūtêśa", "Śeṣa", "Vāsuki", "Ananta",
           "Rukmiṇī", "Satya-bhāmā", "Yaśodā", "Nanda", "Kausalyā", "Kaikeyī", "Daśa-ratha", "Janaka", "Draupadī",
           "Kuntī", "Gāndhārī", "Dhṛta-rāṣṭra", "Duryodhana", "Abhimanyu", "Subhadrā", "Pāṇḍu", "Vidura",
           "Mārkaṇḍeya", "Nakula", "Saha-deva", "Ghaṭotkaca", "Aśvatthāman", "Kṛpa", "Śiva-Rudra", "Rudra-Śiva",
           "Śiva or Viṣṇu", "Viṣṇu or Śiva", "Viṣṇu or Kṛṣṇa", "Kṛṣṇa or Viṣṇu", "Durgā or Pārvatī", "Pārvatī or Durgā",
           "Hara", "Mahêśvara", "Viśva-karman", "Viśvakarman", "Dhanvantari", "Āditya", "Ādityas"]
DEITY_SET = set(DEITIES)

PERSON_M = {"man", "men", "son", "sons", "author", "authors", "king", "kings", "prince", "princes", "poet", "poets",
            "teacher", "teachers", "Ṛṣi", "Ṛṣis", "Brāhman", "Brāhmans", "Muni", "Munis", "father", "pupil", "warrior",
            "sage", "sages", "minister", "preceptor", "grandson", "descendant", "astronomer", "physician", "scholar",
            "scholars", "merchant", "disciple", "hero", "chief", "grammarian", "lexicographer", "founder",
            "commentator", "writer", "brother", "ancient", "celebrated", "well-known", "scholiast", "persons",
            "mythical", "monarch", "chieftain", "lawgiver", "saint", "ascetic", "hermit", "devotee", "Arhat", "Jina",
            "Buddha", "Bodhisattva", "Tathāgata", "Pratyeka-buddha", "Jaina", "Jain", "Buddhist", "Buddh.",
            "Deva-putra", "son-in-law", "uncle", "husband", "Āṅgirasa", "Manu", "Sādhya", "Āditya", "Viśve", "Marut",
            "Vasu", "Prajā-pati", "learned", "Vedic", "Kṣatriya", "Vaiśya", "ruler", "general", "legendary",
            "Vidyā-dhara", "Gaṇa", "attendant", "attendants", "poet.", "king.", "prince.", "man.", "author.",
            "teacher.", "patriarch", "dramatist", "philosopher", "logician", "minister.", "Brahman", "Ṛṣi."}
PERSON_F = {"woman", "women", "daughter", "daughters", "wife", "wives", "princess", "princesses", "mother", "mothers",
            "Mātṛs", "Mātṛ", "female", "Apsaras", "Apsarases", "Surāṅganā", "Yoginī", "Yoginīs", "goddess",
            "goddesses", "Gandharvī", "Kiṃ-narī", "Kiṃnarī", "Rākṣasī", "queen", "Dākṣāyaṇī", "Kumārī", "Śakti",
            "Gopī", "nymph", "poetess", "sister", "female attendant", "Vidyā-dharī", "Nāga-kanyā", "Nāgī", "Kiṃ-narīs",
            "Surāṅganās", "Mātṛ."}
BEINGS = {"Gandharva", "Gandharvas", "Yakṣa", "Yakṣas", "Nāga", "Nāgas", "serpent-demon", "serpent", "Asura",
          "Asuras", "Dānava", "Dānavas", "Daitya", "Daityas", "Rākṣasa", "Rākṣasas", "Rakṣas", "demon", "demons",
          "Piśāca", "Kiṃ-nara", "Kiṃnara", "Kiṃ-puruṣa", "monkey", "monkeys", "Deva-gandharva", "Guhyaka", "being",
          "god", "gods", "deity", "deities", "divine", "Siddha", "Vānara", "bird", "elephant", "horse", "Dānavī",
          "Daityā", "Asurī", "Yakṣī", "Yakṣiṇī", "Piśācī", "lion", "tortoise", "cow", "bull", "dog", "fish"}
NATURE = {"river", "rivers", "mountain", "mountains", "lake", "lakes", "forest", "star", "stars", "Nakṣatra",
          "Nakṣatras", "planet", "constellation", "tree", "trees", "mountain-range", "sacred river", "river.",
          "mountain."}
MUSIC = {"Rāga", "Rāgas", "Rāgiṇī", "Rāgiṇīs", "metre", "metres", "metre.", "Śruti", "Mūrchanā", "musical", "Tāla"}
SKIP = {"wk.", "wks.", "work", "works", "work.", "works.", "people", "peoples", "partic.", "town", "towns", "town.",
        "place", "places", "place.", "Tīrtha", "Tīrtha.", "ch.", "Comm.", "country", "countries", "class", "Sāman",
        "Sāmans", "Sāman.", "Stotra", "Stotra.", "Tantra", "Tantra.", "Upaniṣad", "Upaniṣad.", "drama", "drama.",
        "poem", "poem.", "school", "schools", "Liṅga", "hell", "hells", "Varṣa", "Dvīpa", "district", "locality",
        "village", "villages", "city", "capital", "temple", "section", "part", "parts", "kind", "form", "number",
        "grammar", "gram.", "treatise", "collection", "dictionary", "commentary", "Pariśiṣṭa", "Ekāha", "Samādhi",
        "festival", "mystical", "Mantra", "Sūtra", "chapter", "tribe", "tribes", "race", "dynasty", "family",
        "families", "certain", "particular", "evil", "Nyāya", "Vedānta", "medical", "astronomical", "Prākṛt",
        "species", "shrub", "plant", "plants", "letter", "hymn", "hymns", "Mantra.", "rite", "ceremony", "Vrata",
        "Kalpa", "Śākhā", "Gotra", "gotra", "verse", "verses", "region", "province", "district.", "sacrifice",
        "sacrificial", "weapon", "magical", "spell", "Āśrama", "hermitage", "realm", "world", "worlds", "Loka",
        "palace", "garden", "grove", "cave", "well", "pond", "tank", "Vihāra", "monastery", "Caitya", "Stūpa",
        "Kalpa.", "game", "Ekāha.", "Ahīna", "Sattra", "Rāga-mālā", "posture", "Āsana", "Mudrā", "Pūjā", "festival.",
        "Vidyā", "charm", "Dhāraṇī", "Prākṛta", "conjunction", "Yoga", "Karaṇa", "Muhūrta", "month", "day", "year",
        "night", "cycle", "Yuga", "era", "Kalpa-sūtra", "law-book", "lexicon", "Kośa", "Purāṇa", "Mahā-purāṇa",
        "Upa-purāṇa", "Smṛti", "Saṃhitā", "Brāhmaṇa", "Āraṇyaka", "Śāstra", "Kāvya", "Campū", "Bhāṇa", "Prahasana",
        "Nāṭaka", "Nāṭikā", "Ākhyāyikā", "story", "tale", "fable", "fabulous", "mythical country", "medicine",
        "drug", "remedy", "perfume", "metal", "mineral", "gem", "jewel", "sword", "bow", "arrow", "conch", "conch-shell",
        "club", "banner", "car", "chariot", "vehicle", "seat", "throne", "umbrella", "tune", "measure",
        "ancestor", "ancestors", "spiritual", "Siddhānta", "Jyotiṣa", "commentaries", "scholia", "gloss", "index",
        "Upaniṣads", "Vedānta.", "law", "laws", "custom", "observance", "penance", "vow", "rule", "1st", "2nd",
        "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th", "13th", "first", "second", "third",
        "fourth", "fifth", "two", "three", "seven", "five", "eight", "one", "2", "3", "5", "7", "8"}


PERSON_M |= {"Rājarṣi", "Cakra-vartin", "Commentator", "person", "Sch", "Śaiva", "Vaiṣṇava", "Buddh", "Aśvins",
             "Rājan", "Vīra", "Siddha", "Yogin", "Ācārya", "Guru"}
BEINGS |= {"tutelary", "Vidyādhara", "celestial", "ape", "snake"}
PERSON_M |= {"renowned", "younger", "copyist", "priest", "servant", "Vṛṣṇi", "royal", "elder", "eldest", "youngest"}
PERSON_F |= {"courtezan"}
DEITY_SET |= {"Lakṣmi", "Bala-deva", "Vālmīki", "Kuvera", "Aruṇa", "Kāma-deva"}
NATURE |= {"Himālaya", "island", "lunar", "Kailāsa", "ocean"}
SKIP |= {"wk", "wks", "Comm", "Comms", "Commentary", "gram", "an", "his", "other", "last", "10", "18", "sacred",
         "modern", "medicinal", "medic", "philos", "Tāntric", "Stotras", "astron", "disease", "gaṇa", "mixed", "kinds",
         "small", "warrior-tribe", "grammatical", "ch", "partic", "island", ""}
NATURE -= {"island"}


def _n(x):
    return x.strip(".")


PERSON_M = {_n(x) for x in PERSON_M}; PERSON_F = {_n(x) for x in PERSON_F}; BEINGS = {_n(x) for x in BEINGS}
NATURE = {_n(x) for x in NATURE}; MUSIC = {_n(x) for x in MUSIC}; SKIP = {_n(x) for x in SKIP}


def name_target(gloss):
    """The words that follow 'N. of' / 'ep. of' / a leading 'of'."""
    g = gloss
    m = re.search(r"(?:N\.|ep\.)\s*of\s+(.{0,80})", g) or re.match(r"(?:(?:m|f|n|mfn|mf|du|pl)\.\s*)*of\s+(.{0,80})", g)
    return m.group(1) if m else ""


def classify(gloss, refs):
    t = name_target(gloss)
    if not t:
        return "skip", ""
    t0 = re.sub(r"^\(?(?:also|prob\.|perh\.|sometimes)\)?\s+", "", t)
    words = re.sub(r"^(?:a|an|the|one of the|one of|sev\.|various|two|several|other|another|du\.|pl\.|"
                   r"some|any|many|certain|celebrated|famous|well-known|great|son of a|wife of a)\s+", "", t0)
    words = re.sub(r"^(?:a|an|the|sev\.|various|two|several|celebrated|famous|great|mythical|ancient|old)\s+", "", words)
    first = re.split(r"[ ,;()]", words)[0].strip(".")
    two = _n(" ".join(words.split()[:2]).strip(".,;"))
    # epithet of a deity: "N. of Śiva", "ep. of Viṣṇu", "N. of Durgā"
    for cand in [two, first, words.split(",")[0].split(";")[0].split(" (")[0].strip(" .")]:
        if cand in DEITY_SET:
            return "epithet", cand
    if t0.startswith(("the sun", "the Sun", "the moon", "the Moon", "the god of", "the goddess")):
        return "epithet", t0.split(",")[0].split(";")[0][:30]
    if first in SKIP or two in SKIP:
        return "skip", first
    if first in PERSON_F or two in PERSON_F:
        return "person_f", first
    if first in PERSON_M or two in PERSON_M:
        return "person", first
    if first in BEINGS or two in BEINGS:
        return "being", first
    if first in NATURE or two in NATURE:
        return "nature", first
    if first in MUSIC or two in MUSIC:
        return "music", first
    if refs and refs[0] in DEITY_SET and words.startswith(refs[0]):
        return "epithet", refs[0]
    return "other", first
