"""Life-story profiles of deities, epic and scriptural figures.

A name that IS a figure, or an epithet of one (Raghunandana = Rāma, Śanaiścara = Śani), carries the
figure's story tags ("direct"). A name that only mentions a figure ("N. of a son of Kṛṣṇa") carries just
the figure tag. Story tags follow the commonly told tradition (epics, Purāṇas, Bible, Qur'ān and
hadith, Sikh history); where traditions differ the most widely known version is used.

STORY: tag id -> label.  FIGURES: key -> dict(
    faith, kind, label, keys (spellings used in the dictionaries for deity targets and references),
    stems (SLP1 stems of names that are this figure), story [story tags], traits [meaning tags]).
"""

STORY = {
    # relationships
    "difficult-marriage": "Difficult marriage / relationship", "separation-from-beloved": "Separation from the beloved",
    "longing-love": "Longing, yearning love (viraha)", "devoted-spouse": "Devoted spouse",
    "ideal-couple": "Ideal couple", "love-marriage": "Love marriage", "abandoned-by-spouse": "Abandoned by spouse",
    "abandoned-spouse": "Abandoned their spouse", "unrequited-love": "Unrequited love", "divine-love": "Divine love",
    "several-spouses": "Several spouses", "one-spouse-vow": "Vow of one spouse", "remarriage": "Second marriage",
    "difficult-father": "Difficult relationship with father", "devoted-to-father": "Devoted to father",
    "devoted-to-mother": "Devoted to mother", "difficult-mother": "Difficult relationship with mother",
    "rejected-by-parent": "Rejected by a parent", "foster-parents": "Raised by foster parents",
    "abandoned-at-birth": "Abandoned at birth", "orphan": "Orphaned", "miraculous-birth": "Miraculous birth",
    "born-late": "Child born after long prayer", "childless": "Childlessness", "many-children": "Many children",
    "loyal-sibling": "Loyal sibling", "sibling-rivalry": "Sibling rivalry", "betrayed-by-kin": "Betrayed by family",
    "loyal-friend": "Loyal friend", "friendship": "Great friendship", "betrayed-by-friend": "Betrayed by a friend",
    "devoted-disciple": "Devoted disciple", "great-teacher": "Great teacher", "motherhood": "Motherhood",
    "protective-parent": "Protective parent", "jealousy": "Jealousy", "rivalry": "Rivalry",
    "co-wife-rivalry": "Rivalry between co-wives",
    # fate and life arc
    "exile": "Exile", "wandering": "Wandering, homelessness", "fall-from-high-position": "Fall from a high position",
    "rise-from-humble-origins": "Rise from humble origins", "restoration": "Restoration after loss",
    "lost-kingdom": "Lost kingdom", "early-death": "Early death", "tragic-death": "Tragic death",
    "martyrdom": "Martyrdom", "self-sacrifice": "Self-sacrifice", "sacrifice-for-others": "Sacrifice for others",
    "long-life": "Long life / immortality", "rebirth": "Rebirth", "curse": "Under a curse",
    "curses-others": "Curses others", "boon": "Blessed with a boon", "redemption": "Redemption",
    "repentance": "Repentance", "forgiveness": "Forgiveness", "retribution": "Retribution, karma",
    "justice": "Justice", "karma": "Karma, consequences", "test-of-faith": "Test of faith", "trials": "Trials and suffering",
    "patience-in-adversity": "Patience in adversity", "delay": "Delays, slow results", "slow": "Slow, steady",
    "hard-work": "Hard work", "discipline": "Discipline", "austerity": "Austerity, penance",
    "renunciation": "Renunciation", "enlightenment": "Enlightenment", "liberation": "Liberation",
    "humility": "Humility", "pride-and-fall": "Pride before a fall", "arrogance": "Arrogance",
    "deceived": "Deceived", "deceiver": "Trickery, cunning", "victory": "Victory", "defeat": "Defeat",
    "war": "War", "duty-over-happiness": "Duty over personal happiness", "keeps-promises": "Keeps promises",
    "broken-vow": "Broken vow", "great-vow": "Great vow", "loyalty": "Loyalty", "obedience": "Obedience",
    "rebellion": "Rebellion", "outsider": "Outsider", "injustice-suffered": "Suffered injustice",
    "public-humiliation": "Public humiliation", "revenge": "Revenge", "chastity-tested": "Chastity tested",
    "lifelong-celibacy": "Lifelong celibacy", "illness": "Illness or disability", "disability": "Disability",
    "blindness": "Blindness", "poverty": "Poverty", "wealth-and-loss": "Wealth gained and lost",
    "kingship": "Kingship", "ideal-ruler": "Ideal ruler", "lost-children": "Loss of children",
    "grief": "Grief", "loneliness": "Loneliness", "steadfast-faith": "Steadfast faith", "miracles": "Miracles",
    "prophecy": "Prophecy", "divine-revelation": "Divine revelation", "persecution": "Persecution",
    "migration": "Migration, journey to a new land", "long-journey": "Long journey", "imprisonment": "Imprisonment",
    "slavery": "Slavery / servitude", "rescue": "Rescue", "dreams": "Dreams and visions",
    "generosity": "Generosity, capacity to give", "wish-fulfilling": "Wish-fulfilling", "hospitality": "Hospitality",
    "nurturing": "Nurturing, feeding others", "healing": "Healing", "learning": "Learning, scholarship",
    "eloquence": "Eloquence", "poetry": "Poetry", "music": "Music", "dance": "Dance", "beauty": "Beauty",
    "playfulness": "Playfulness (līlā)", "mischief": "Mischief", "childhood-wonder": "Wonder-filled childhood",
    "protection": "Protection", "slayer-of-demons": "Slayer of demons", "destroyer": "Destroyer of evil",
    "creation": "Creation", "preservation": "Preservation", "transformation": "Transformation",
    "fierce-form": "Fierce form", "wrath": "Wrath", "compassion": "Compassion", "motherly-love": "Motherly love",
    "fertility": "Fertility", "prosperity": "Prosperity", "fortune-fickle": "Fickle fortune",
    "malefic": "Feared, malefic influence", "benefic": "Benefic, auspicious influence", "night": "Night, darkness",
    "eclipse": "Eclipse", "time": "Time", "death": "Death", "underworld": "Underworld", "ancestor": "Ancestor",
    "founder": "Founder of a line or faith", "lineage": "Head of a great lineage", "warrior-hero": "Warrior hero",
    "archer": "Great archer", "strength": "Great strength", "speed": "Speed", "devotion": "Devotion",
    "servant-devotee": "Servant devotee", "messenger": "Messenger", "wisdom": "Wisdom", "truthfulness": "Truthfulness",
    "righteousness": "Righteousness", "integrity": "Integrity", "courage": "Courage", "leadership": "Leadership",
    "obstacle-remover": "Remover of obstacles", "new-beginnings": "New beginnings", "asceticism": "Asceticism",
    "householder": "Householder life", "cosmic-dance": "Cosmic dance", "half-woman": "Union of male and female",
    "illusion": "Illusion, māyā", "speech": "Speech, knowledge", "rivers": "Holy river", "purification": "Purification",
    "descent-from-heaven": "Descent from heaven", "contested-prize": "A prize fought over",
    "fragrance": "Fragrance", "night-blooming": "Blooms at night", "heavenly": "Heavenly", "heart-to-give": "Heart to give",
    "dark-complexion": "Dark complexion", "fair-complexion": "Fair complexion", "trickster-child": "Butter thief, playful child",
    "charioteer": "Charioteer, guide", "counsellor": "Counsellor, advisor", "strategist": "Strategist",
    "gambling": "Gambling and its ruin", "dharma-dilemma": "Moral dilemma", "loyal-to-wrong-side": "Loyal to the wrong side",
    "unrecognised-merit": "Merit not recognised", "birth-secret": "Secret of birth", "brother-feud": "Feud between brothers",
    "vow-of-silence": "Vow of silence", "teacher-and-student": "Teacher and student", "fidelity": "Fidelity",
    "trial-by-fire": "Trial by fire", "earth-born": "Born of the earth", "returns-to-earth": "Returned to the earth",
    "single-parent": "Single parent", "twins": "Twins", "kidnapped": "Kidnapped", "bride-stolen": "Abducted bride",
    "eloped": "Eloped", "self-choice-marriage": "Chose own husband (svayaṃvara)", "devoted-to-husband": "Devoted to husband",
    "brought-back-from-death": "Brought back from death", "defies-death": "Defies death", "outwits-death": "Outwits death",
    "patience": "Patience", "faith-in-god": "Faith in God", "submission-to-god": "Submission to God",
    "covenant": "Covenant", "chosen": "Chosen by God", "law-giver": "Law-giver", "liberator": "Liberator of a people",
    "shepherd": "Shepherd", "kingdom-builder": "Builder of a kingdom", "temple-builder": "Temple builder",
    "wisdom-king": "Wise king", "moral-failure": "Moral failure", "father-of-nations": "Father of nations",
    "sacrifice-of-son": "Sacrifice of a son", "betrayal": "Betrayal", "resurrection": "Resurrection",
    "crucifixion": "Crucifixion", "virgin-birth": "Virgin birth", "apostle": "Apostle", "evangelist": "Evangelist",
    "doubt": "Doubt, then faith", "denial-and-return": "Denial and return", "conversion": "Conversion",
    "missionary": "Missionary journeys", "prophet-of-god": "Prophet of God", "seal-of-prophets": "Seal of the prophets",
    "orphan-prophet": "Orphan who became a leader", "people-of-the-house": "People of the Prophet's house",
    "battle-of-karbala": "Karbala", "first-believer": "First believer", "merchant": "Trade, merchant life",
    "scholar-saint": "Scholar and saint", "warrior-saint": "Warrior-saint", "equality": "Equality of all people",
    "service": "Selfless service (seva)", "khalsa": "Khalsa", "martyr-for-faith": "Martyr for faith",
    "hymns": "Composer of hymns", "community-kitchen": "Community kitchen (langar)", "fire-temple": "Sacred fire",
    "good-thoughts": "Good thoughts, words, deeds", "nonviolence": "Non-violence (ahiṃsā)", "omniscience": "Omniscience",
    "middle-way": "The middle way", "awakening": "Awakening", "mercy": "Mercy",
}

# kind: deity, avatar, goddess, sage, hero, heroine, king, demon, planet, being, prophet, saint, guru, apostle ...
F = {}


def fig(key, faith, kind, keys, stems, story, traits=(), label=None, family=()):
    F[key] = {"faith": faith, "kind": kind, "keys": list(keys), "stems": list(stems), "story": list(story),
              "traits": list(traits), "label": label or key, "family": list(family)}


# ---------------------------------------------------------------- Hindu: the great gods
fig("Viṣṇu", "hindu", "deity", ["Viṣṇu", "Nārāyaṇa", "Hari", "Viṣṇu-Kṛṣṇa", "Vāsudeva", "Veṅkaṭeśvara", "Veṅkaṭeśa"],
    ["vizRu", "nArAyaRa", "hari", "janArdana", "acyuta", "padmanABa", "keSava", "mADava", "SrIpati", "lakzmIpati", "vEkuRWa",
     "SrInivAsa", "veNkaweSvara", "veNkaweSa", "trivikrama", "upendra", "hfzIkeSa", "dAmodara", "puruzottama", "SrIDara"],
    ["preservation", "protection", "righteousness", "compassion", "devotion", "ideal-couple", "slayer-of-demons",
     "transformation", "prosperity"], ["preserver", "protector", "all-pervading", "dharma"])
fig("Veṅkaṭeśvara", "hindu", "deity", ["Veṅkaṭeśvara", "Veṅkaṭeśa", "Bālājī", "Śrīnivāsa"], ["veNkaweSvara", "veNkaweSa", "SrInivAsa", "bAlAjI", "govinda"],
    ["prosperity", "devotion", "generosity", "boon", "love-marriage", "wealth-and-loss", "keeps-promises"],
    ["wealth", "grace", "protector"])
fig("Śiva", "hindu", "deity", ["Śiva", "Rudra-Śiva", "Śiva-Rudra", "Śaṃkara", "Mahādeva", "Śambhu", "Hara", "Maheśvara"],
    ["Siva", "SaMkara", "SamBu", "maheSa", "maheSvara", "hara", "nIlakaRWa", "candraSeKara", "girISa", "umApati",
     "paSupati", "sadASiva", "viSveSvara", "tryambaka", "BUteSa", "gaNgADara", "mahAdeva", "mftyuMjaya", "naWarAja",
     "BOleSa", "ISAna", "SUlin", "pinAkin", "kapardin", "trilocana", "virUpAkza", "SitikaRWa"],
    ["asceticism", "austerity", "transformation", "destroyer", "cosmic-dance", "compassion", "wrath", "fierce-form",
     "householder", "ideal-couple", "separation-from-beloved", "grief", "boon", "self-sacrifice", "defies-death",
     "renunciation", "liberation"], ["destruction", "yoga", "mountain", "moon", "serpent", "holy"])
fig("Rudra", "hindu", "deity", ["Rudra"], ["rudra"], ["wrath", "fierce-form", "healing", "destroyer", "protection"], ["fierce", "health", "wind"])
fig("Bhairava", "hindu", "deity", ["Bhairava"], ["BErava", "kAlaBErava"], ["fierce-form", "protection", "time", "death", "wrath", "repentance"],
    ["fierce", "time", "protector"])
fig("Dakṣiṇāmūrti", "hindu", "deity", ["Dakṣiṇāmūrti"], ["dakziRAmUrti"], ["great-teacher", "wisdom", "vow-of-silence", "teacher-and-student"],
    ["teacher", "knowledge", "wisdom"])
fig("Naṭarāja", "hindu", "deity", ["Naṭarāja"], ["naWarAja", "nawarAja", "nawezvara"], ["cosmic-dance", "creation", "destroyer", "transformation"],
    ["dance", "art"])
fig("Ardhanārīśvara", "hindu", "deity", ["Ardhanārīśvara"], ["arDanArISvara"], ["half-woman", "ideal-couple", "divine-love"],
    ["one", "love"])
fig("Harihara", "hindu", "deity", ["Harihara"], ["harihara"], ["half-woman", "preservation", "destroyer"], ["one"])
fig("Brahmā", "hindu", "deity", ["Brahmā", "Brahman", "Prajā-pati", "Pitāmaha", "Vidhi"],
    ["brahman", "viDi", "viriYci", "pitAmaha", "kamalAsana", "caturAnana", "svayamBU", "prajApati", "hiraRyagarBa",
     "kamalodBava", "padmayoni", "DAtf", "viDAtf", "lokeSa", "aRqaja", "druhiRa"],
    ["creation", "wisdom", "speech", "curse", "pride-and-fall", "boon"], ["creator", "veda", "lotus"])
fig("Rāma", "hindu", "avatar", ["Rāma", "Rāmacandra", "Raghunātha", "Dāśarathi", "Rāghava"],
    ["rAma", "rAGava", "raGunATa", "raGupati", "raGuvIra", "dASaraTi", "rAmacandra", "raGunandana", "sItApati",
     "jAnakInATa", "kOsalyAnandana", "raGunAyaka", "raGUttama", "kodaRqarAma", "sItArAma", "raGuvara", "raGukulottama"],
    ["exile", "separation-from-beloved", "difficult-marriage", "abandoned-spouse", "duty-over-happiness", "ideal-ruler",
     "devoted-to-father", "obedience", "keeps-promises", "loyal-sibling", "one-spouse-vow", "slayer-of-demons",
     "victory", "righteousness", "grief", "single-parent", "kingship", "dharma-dilemma", "long-journey"],
    ["dharma", "king", "bow", "truth"], family=["Sītā", "Lakṣmaṇa", "Bharata", "Hanumān", "Daśaratha"])
fig("Sītā", "hindu", "goddess", ["Sītā", "Jānakī", "Vaidehī", "Maithilī"],
    ["sItA", "jAnakI", "vEdehI", "mETilI", "janakajA", "janakanandinI", "BUmijA", "janakAtmajA", "janakasutA", "rAmapriyA"],
    ["earth-born", "foster-parents", "self-choice-marriage", "exile", "kidnapped", "separation-from-beloved",
     "chastity-tested", "trial-by-fire", "abandoned-by-spouse", "difficult-marriage", "single-parent", "motherhood",
     "patience-in-adversity", "fidelity", "devoted-to-husband", "returns-to-earth", "steadfast-faith", "injustice-suffered", "twins"],
    ["purity", "patience", "earth", "devotion"])
fig("Lakṣmaṇa", "hindu", "hero", ["Lakṣmaṇa", "Saumitri"], ["lakzmaRa", "sOmitri"],
    ["loyal-sibling", "loyalty", "service", "exile", "self-sacrifice", "warrior-hero", "wrath", "brought-back-from-death"],
    ["devotion", "warrior"])
fig("Bharata", "hindu", "hero", ["Bharata"], ["Barata"],
    ["loyal-sibling", "renunciation", "duty-over-happiness", "difficult-mother", "integrity", "humility", "kingship"],
    ["devotion", "dharma"])
fig("Śatrughna", "hindu", "hero", ["Śatru-ghna", "Śatrughna"], ["Satruγna", "SatruGna"], ["loyal-sibling", "warrior-hero", "service"])
fig("Daśaratha", "hindu", "king", ["Daśa-ratha", "Daśaratha"], ["daSaraTa"],
    ["born-late", "several-spouses", "co-wife-rivalry", "keeps-promises", "grief", "curse", "separation-from-beloved", "tragic-death", "kingship"])
fig("Kausalyā", "hindu", "heroine", ["Kausalyā"], ["kOsalyA"], ["motherhood", "separation-from-beloved", "grief", "patience", "co-wife-rivalry"])
fig("Kaikeyī", "hindu", "heroine", ["Kaikeyī"], ["kEkeyI"], ["jealousy", "boon", "repentance", "co-wife-rivalry", "deceived", "courage"])
fig("Sumitrā", "hindu", "heroine", ["Sumitrā"], ["sumitrA"], ["motherhood", "self-sacrifice", "humility"])
fig("Ūrmilā", "hindu", "heroine", ["Ūrmilā"], ["UrmilA"], ["separation-from-beloved", "self-sacrifice", "patience-in-adversity", "loneliness"])
fig("Hanumān", "hindu", "deity", ["Hanumān", "Hanumat", "Āñjaneya", "Māruti"],
    ["hanumat", "mAruti", "AYjaneya", "pavanasuta", "vAyuputra", "anjaneya", "bajaraNga", "kesarinandana", "rAmadUta", "aYjanIsuta"],
    ["servant-devotee", "devotion", "strength", "courage", "humility", "lifelong-celibacy", "messenger", "speed",
     "curse", "boon", "long-life", "rescue", "obstacle-remover", "protection", "loyalty"],
    ["strength", "devotion", "monkey", "wind", "courage"])
fig("Kṛṣṇa", "hindu", "avatar", ["Kṛṣṇa", "Govinda", "Gopāla", "Viṣṇu-Kṛṣṇa", "Vāsudeva", "Keśava", "Mādhava"],
    ["kfzRa", "govinda", "gopAla", "mADava", "keSava", "mukunda", "murAri", "vAsudeva", "SyAma", "mohana", "devakInandana",
     "yaSodAnandana", "nandanandana", "gopIjanavallaBa", "rADAvallaBa", "rADAramaRa", "rADAkAnta", "pArTasAraTi",
     "girIDara", "giriDara", "vaMSIDara", "muralIDara", "kanhEyA", "vanamAlin", "dvArakADISa", "yAdava", "kaMsAri"],
    ["foster-parents", "miraculous-birth", "playfulness", "trickster-child", "divine-love", "separation-from-beloved",
     "several-spouses", "friendship", "charioteer", "counsellor", "strategist", "great-teacher", "slayer-of-demons",
     "music", "dark-complexion", "protection", "deceiver", "dharma-dilemma", "curse", "tragic-death", "migration", "beauty"],
    ["love", "music", "attractive", "wisdom", "darkness"], family=["Rādhā", "Rukmiṇī", "Balarāma", "Yaśodā", "Devakī", "Arjuna"])
fig("Rādhā", "hindu", "goddess", ["Rādhā", "Rādhikā"], ["rADA", "rADikA", "vfzaBAnujA", "kfzRapriyA", "kfzRavallaBA", "SyAmapriyA"],
    ["divine-love", "longing-love", "separation-from-beloved", "difficult-marriage", "unrequited-love", "devotion",
     "beauty", "music", "dance", "loneliness", "playfulness"], ["love", "devoted-love", "beloved", "devotion"])
fig("Rukmiṇī", "hindu", "goddess", ["Rukmiṇī"], ["rukmiRI"],
    ["eloped", "bride-stolen", "devoted-to-husband", "co-wife-rivalry", "prosperity", "self-choice-marriage", "love-marriage"],
    ["wealth", "love", "devotion"])
fig("Satyabhāmā", "hindu", "heroine", ["Satya-bhāmā", "Satyabhāmā"], ["satyaBAmA"],
    ["co-wife-rivalry", "jealousy", "pride-and-fall", "courage", "warrior-hero", "contested-prize"], ["courage", "beauty"])
fig("Balarāma", "hindu", "deity", ["Bala-rāma", "Bala-deva", "Balarāma", "Baladeva", "Saṃkarṣaṇa"],
    ["balarAma", "baladeva", "saMkarzaRa", "halaDara", "haladara", "rOhiReya", "revatIramaRa", "halAyuDa", "musalin"],
    ["loyal-sibling", "strength", "miraculous-birth", "teacher-and-student", "wrath", "fertility"], ["strength", "fertility"])
fig("Yaśodā", "hindu", "heroine", ["Yaśodā"], ["yaSodA"], ["foster-parents", "motherly-love", "motherhood", "childhood-wonder", "separation-from-beloved"],
    ["mother", "love"])
fig("Devakī", "hindu", "heroine", ["Devakī"], ["devakI"], ["imprisonment", "lost-children", "grief", "motherhood", "separation-from-beloved", "patience-in-adversity"],
    ["mother"])
fig("Vasudeva", "hindu", "hero", ["Vasu-deva", "Vasudeva"], ["vasudeva", "Anakadundubhi"], ["imprisonment", "lost-children", "courage", "rescue", "keeps-promises"],
    ["father"])
fig("Nanda", "hindu", "hero", ["Nanda"], ["nanda"], ["foster-parents", "protective-parent", "generosity"], ["father", "joy"])
fig("Narasiṃha", "hindu", "avatar", ["Narasiṃha", "Nṛsiṃha"], ["narasiMha", "nfsiMha", "narahari"],
    ["fierce-form", "protection", "slayer-of-demons", "wrath", "rescue", "devotion", "justice"], ["lion", "fierce", "protector"])
fig("Vāmana", "hindu", "avatar", ["Vāmana", "Trivikrama"], ["vAmana", "trivikrama", "upendra"], ["humility", "deceiver", "victory", "restoration"],
    ["infinite"])
fig("Paraśurāma", "hindu", "avatar", ["Paraśu-rāma", "Paraśurāma", "Bhārgava", "Jāmadagnya"],
    ["paraSurAma", "jAmadagnya", "BArgavarAma"], ["wrath", "revenge", "devoted-to-father", "obedience", "great-teacher", "long-life", "asceticism", "curses-others"],
    ["warrior", "fierce"])
fig("Matsya", "hindu", "avatar", ["Matsya"], ["matsya"], ["rescue", "protection", "preservation"], ["fish"])
fig("Kūrma", "hindu", "avatar", ["Kūrma"], ["kUrma"], ["patience", "preservation", "steadfast-faith"], ["steadfast"])
fig("Varāha", "hindu", "avatar", ["Varāha"], ["varAha"], ["rescue", "slayer-of-demons", "protection", "strength"], ["earth"])
fig("Kalki", "hindu", "avatar", ["Kalki", "Kalkin"], ["kalkin", "kalki"], ["new-beginnings", "destroyer", "justice", "prophecy"], ["horse", "sword"])
fig("Buddha", "buddhist", "deity", ["Buddha", "Śākya-muni", "Śākyamuni", "Tathāgata", "Gautama", "Sugata"],
    ["budDa", "SAkyamuni", "taTAgata", "sugata", "siddhArTa", "sidDArTa", "gOtama", "jina", "SAkyasiMha", "sarvajYa", "lokajit"],
    ["renunciation", "enlightenment", "awakening", "compassion", "middle-way", "great-teacher", "nonviolence", "abandoned-spouse",
     "wandering", "asceticism", "kingship"], ["enlightenment", "peace", "compassion", "wisdom"])
fig("Lakṣmī", "hindu", "goddess", ["Lakṣmī", "Lakṣmi", "Śrī", "Kamalā", "Padmā", "Indirā", "Ramā"],
    ["lakzmI", "SrI", "ramA", "kamalA", "padmA", "indirA", "BArgavI", "haripriyA", "padmAvatI", "mahAlakzmI",
     "kzIrasAgarasutA", "kzIrAbDitanayA", "jaladhijA", "viSNupriyA", "vizRupriyA", "lokamAtf", "padmAlayA"],
    ["prosperity", "fortune-fickle", "beauty", "ideal-couple", "devoted-spouse", "generosity", "descent-from-heaven", "miraculous-birth"],
    ["wealth", "lotus", "auspicious", "beauty"])
fig("Pārvatī", "hindu", "goddess", ["Pārvatī", "Umā", "Gaurī", "Girijā", "Bhavānī", "Aparṇā", "Śivā"],
    ["pArvatI", "umA", "gOrI", "girijA", "BavAnI", "aparRA", "SivA", "SElajA", "adrijA", "himavatsutA", "girisutA", "SElasutA", "haimavatI"],
    ["austerity", "devoted-spouse", "ideal-couple", "rebirth", "motherhood", "longing-love", "difficult-father",
     "self-choice-marriage", "transformation", "half-woman", "patience"], ["mountain", "devotion", "mother", "love"])
fig("Satī", "hindu", "goddess", ["Satī", "Dākṣāyaṇī"], ["satI", "dAkzAyaRI"],
    ["difficult-father", "self-sacrifice", "tragic-death", "rebirth", "devoted-spouse", "public-humiliation", "love-marriage"],
    ["devotion", "purity", "fire"])
fig("Durgā", "hindu", "goddess", ["Durgā", "the goddess Durgā", "Caṇḍī", "Caṇḍikā", "Mahiṣamardinī", "Ambikā", "Kātyāyanī"],
    ["durgA", "caRqI", "caRqikA", "ambikA", "kAtyAyanI", "mahizAsuramardinI", "mahizamardinI", "jagadambA", "sinhavAhinI", "siMhavAhinI"],
    ["slayer-of-demons", "protection", "fierce-form", "victory", "motherly-love", "courage", "wrath", "creation"],
    ["warrior", "lion", "protector", "strength", "mother"])
fig("Kālī", "hindu", "goddess", ["Kālī", "Kālikā", "Cāmuṇḍā", "Bhadrakālī"], ["kAlI", "kAlikA", "cAmuRqA", "BadrakAlI", "mahAkAlI", "SyAmA"],
    ["fierce-form", "wrath", "time", "death", "liberation", "slayer-of-demons", "motherly-love", "transformation", "dark-complexion"],
    ["fierce", "time", "darkness", "death", "protector"])
fig("Lalitā", "hindu", "goddess", ["Lalitā", "Tripurasundarī", "Rājarājeśvarī", "Kāmākṣī", "Kāmeśvarī"],
    ["lalitA", "tripurasundarI", "rAjarAjeSvarI", "kAmAkzI", "kAmeSvarI", "SrIvidyA", "zoqaSI", "mInAkzI", "BuvaneSvarI"],
    ["beauty", "playfulness", "slayer-of-demons", "ideal-couple", "divine-love", "creation", "boon", "liberation"],
    ["beauty", "queen", "attractive", "mother"])
fig("Kāmākṣī", "hindu", "goddess", ["Kāmākṣī"], ["kAmAkzI"], ["austerity", "devoted-spouse", "boon", "generosity", "beauty"], ["beauty", "eyes", "love"])
fig("Annapūrṇā", "hindu", "goddess", ["Annapūrṇā"], ["annapUrRA"], ["nurturing", "generosity", "hospitality", "motherly-love", "prosperity"],
    ["fertility", "abundance", "mother"])
fig("Sarasvatī", "hindu", "goddess", ["Sarasvatī", "the goddess Sarasvatī", "Vāṇī", "Bhāratī", "Śāradā", "Vāgdevī", "Vāgīśvarī"],
    ["sarasvatI", "vARI", "BAratI", "SAradA", "vAgdevI", "vAgISvarI", "vINApARi", "vIRApARI", "brAhmI", "SArade", "hamsavAhinI", "haMsavAhinI"],
    ["learning", "speech", "music", "eloquence", "poetry", "wisdom", "purification", "rivers", "renunciation"],
    ["knowledge", "music", "speech", "swan", "river", "white"])
fig("Gāyatrī", "hindu", "goddess", ["Gāyatrī", "Sāvitrī"], ["gAyatrI"], ["wisdom", "purification", "learning", "devotion"], ["mantra", "light", "sun", "veda"])
fig("Sāvitrī", "hindu", "heroine", ["Sāvitrī"], ["sAvitrI"],
    ["self-choice-marriage", "devoted-to-husband", "outwits-death", "brought-back-from-death", "courage", "great-vow", "fidelity", "wisdom"],
    ["devotion", "courage", "wisdom"])
fig("Gaṅgā", "hindu", "goddess", ["Gaṅgā", "Ganges", "Jāhnavī", "Bhāgīrathī", "Mandākinī"],
    ["gaNgA", "jAhnavI", "BAgIraTI", "mandAkinI", "suranadI", "tripaTagA", "devanadI", "suraDunI"],
    ["descent-from-heaven", "purification", "liberation", "lost-children", "curse", "motherhood", "rivers", "difficult-marriage"],
    ["river", "purity", "water", "holy"])
fig("Yamunā", "hindu", "goddess", ["Yamunā", "Kālindī"], ["yamunA", "kAlindI"], ["rivers", "divine-love", "loyal-sibling", "dark-complexion"], ["river", "love"])
fig("Kāverī", "hindu", "goddess", ["Kāverī"], ["kAverI"], ["rivers", "self-sacrifice", "generosity", "devoted-spouse"], ["river", "fertility"])
fig("Narmadā", "hindu", "goddess", ["Narmadā", "Revā"], ["narmadA", "revA"], ["rivers", "purification", "lifelong-celibacy"], ["river"])
fig("Tulasī", "hindu", "goddess", ["Tulasī", "Vṛndā"], ["tulasI", "vfndA"],
    ["devoted-spouse", "curse", "curses-others", "deceived", "transformation", "purification", "devotion", "tragic-death"],
    ["basil", "purity", "devotion"])
fig("Godā", "hindu", "saint", ["Godā", "Āṇḍāl"], ["godA", "ANqAl", "AndAl"], ["divine-love", "longing-love", "foster-parents", "poetry", "devotion", "abandoned-at-birth"],
    ["devotion", "poet", "love"])
fig("Gaṇeśa", "hindu", "deity", ["Gaṇeśa", "Gaṇa-pati", "Vināyaka", "Gajānana", "Gaṇapati"],
    ["gaReSa", "gaRapati", "vinAyaka", "gajAnana", "gaRanATa", "viGnarAja", "ekadanta", "lambodara", "viGneSvara", "gajavadana",
     "heramba", "vakratuRqa", "gaRADipa", "siddhivinAyaka", "suKakarta", "BAlacandra", "dvEmAtura"],
    ["obstacle-remover", "new-beginnings", "wisdom", "learning", "devoted-to-mother", "difficult-father", "brought-back-from-death",
     "playfulness", "transformation", "lifelong-celibacy", "prosperity"], ["elephant", "wisdom", "obstacle-remover", "auspicious"])
fig("Subrahmaṇya", "hindu", "deity", ["Subrahmaṇya", "Skanda", "Kārttikeya", "Kumāra", "Murugan", "Ṣaṇmukha", "Guha"],
    ["skanda", "kumAra", "kArtikeya", "kArttikeya", "zaRmuKa", "guha", "subrahmaRya", "mahAsena", "zaqAnana", "SaravaRaBava",
     "murugan", "senAnI", "krOYcadAraRa", "tArakajit", "SaktiDara", "mayUravAhana", "SiKivAhana", "vallIkAnta", "devasenApati"],
    ["warrior-hero", "slayer-of-demons", "miraculous-birth", "foster-parents", "great-teacher", "difficult-father", "several-spouses",
     "renunciation", "youthful-hero" if False else "courage", "victory", "leadership"], ["warrior", "peacock", "youth", "victory", "spear" if False else "weapon"])
fig("Vallī", "hindu", "goddess", ["Vallī"], ["vallI"], ["love-marriage", "outsider", "foster-parents", "divine-love", "eloped"], ["love", "creeper"])
fig("Devasenā", "hindu", "goddess", ["Devasenā"], ["devasenA"], ["devoted-spouse", "co-wife-rivalry", "kingship"], ["queen"])
fig("Indra", "hindu", "deity", ["Indra", "Śakra", "Purandara", "Vāsava", "Maghavan"],
    ["indra", "Sakra", "purandara", "vAsava", "maGavan", "SacIpati", "surapati", "devendra", "vajrin", "sahasrAkza", "vftrahan", "devarAja", "surendra"],
    ["kingship", "warrior-hero", "slayer-of-demons", "pride-and-fall", "curse", "lost-kingdom", "restoration", "jealousy", "arrogance", "fall-from-high-position"],
    ["king", "lightning", "rain", "heaven", "weapon"])
fig("Śacī", "hindu", "goddess", ["Śacī", "Indrāṇī", "Paulomī"], ["SacI", "indrARI", "pOlomI"], ["devoted-spouse", "fidelity", "chastity-tested", "patience-in-adversity"], ["queen", "strength"])
fig("Agni", "hindu", "deity", ["Agni"], ["agni", "anala", "pAvaka", "vahni", "hutASana", "jAtavedas", "vESvAnara", "jvalana", "kfSAnu"],
    ["purification", "messenger", "curse", "transformation", "trial-by-fire"], ["fire", "purity", "sacrifice-ritual", "light"])
fig("Vāyu", "hindu", "deity", ["Vāyu", "the god of wind", "Pavana", "Māruta"], ["vAyu", "pavana", "anila", "mAruta", "samIraRa", "prabhaYjana", "mAtariSvan"],
    ["speed", "strength", "protective-parent"], ["wind", "strength"])
fig("Varuṇa", "hindu", "deity", ["Varuṇa", "the god of water (Varuṇa)"], ["varuRa", "pracetas", "apAmpati", "jalADipa"],
    ["justice", "law-giver", "righteousness", "truthfulness"], ["ocean", "water", "truth", "dharma"])
fig("Sūrya", "hindu", "deity", ["Sūrya", "sun", "Sun", "Āditya", "Savitṛ", "the god of the sun", "Ravi", "Bhāskara"],
    ["sUrya", "ravi", "Aditya", "BAskara", "BAnu", "arka", "divAkara", "dinakara", "praBAkara", "mihira", "vivasvat", "mArtaRqa", "savitf", "aMSumAlin", "sahasrAMSu"],
    ["difficult-marriage", "abandoned-by-spouse", "difficult-father" if False else "rejected-by-parent", "healing", "leadership", "kingship", "many-children", "creation"],
    ["sun", "light", "radiance" if False else "light", "health"])
fig("Candra", "hindu", "planet", ["Soma", "Candra", "moon", "Moon"], ["candra", "soma", "indu", "SaSin", "SaSANka", "niSAkara", "candramas", "SItAMSu", "sudhAMSu", "himAMSu", "kalAniDi", "mfgANka"],
    ["curse", "illness", "restoration", "several-spouses", "favouritism" if False else "jealousy", "beauty", "fortune-fickle", "bride-stolen"],
    ["moon", "beauty", "nectar", "calm" if False else "peace"])
fig("Śani", "hindu", "planet", ["Śani", "Śanaiścara", "Saturn"], ["Sani", "SanEScara", "manda", "sOri", "CAyAsuta", "SanEScarya", "kONa", "asita", "mandagati"],
    ["slow", "delay", "hard-work", "discipline", "justice", "karma", "retribution", "difficult-father", "rejected-by-parent",
     "fall-from-high-position", "trials", "patience-in-adversity", "disability", "dark-complexion", "malefic", "long-life", "austerity", "asceticism"],
    ["planet-saturn", "dharma", "patience", "discipline", "darkness"])
fig("Maṅgala", "hindu", "planet", ["Maṅgala", "Mars", "Aṅgāraka", "Kuja"], ["maNgala", "aNgAraka", "kuja", "BOma", "BUmiputra"],
    ["warrior-hero", "courage", "wrath", "earth-born", "malefic"], ["planet-mars", "warrior", "fire"])
fig("Budha", "hindu", "planet", ["Budha", "Mercury"], ["buDa", "sOmya", "rOhiReya"], ["wisdom", "learning", "birth-secret", "eloquence", "difficult-father"], ["planet-mercury", "intellect"])
fig("Bṛhaspati", "hindu", "planet", ["Bṛhas-pati", "Bṛhaspati", "Guru", "Jupiter"], ["bfhaspati", "vAcaspati", "surAcArya", "DizaRa", "jIva", "gIzpati"],
    ["great-teacher", "wisdom", "counsellor", "eloquence", "difficult-marriage", "benefic"], ["planet-jupiter", "teacher", "wisdom", "knowledge"])
fig("Śukra", "hindu", "planet", ["Śukra", "Uśanas", "Venus", "Kāvya"], ["Sukra", "uSanas", "kAvya", "BArgava", "dEtyaguru"],
    ["great-teacher", "counsellor", "brought-back-from-death", "disability", "loyal-to-wrong-side", "benefic", "poetry"],
    ["planet-venus", "teacher", "beauty", "wisdom"])
fig("Rāhu", "hindu", "planet", ["Rāhu"], ["rAhu", "svarBAnu", "sEMhikeya"], ["eclipse", "deceiver", "malefic", "illusion", "revenge"], ["planet-rahu", "darkness", "demon"])
fig("Ketu", "hindu", "planet", ["Ketu"], ["ketu"], ["eclipse", "renunciation", "liberation", "malefic"], ["planet-ketu", "banner"])
fig("Yama", "hindu", "deity", ["Yama", "Dharma-rāja", "Antaka"], ["yama", "DarmarAja", "antaka", "kftAnta", "Samana", "vEvasvata", "kAla", "pitfpati", "daRqaDara"],
    ["death", "justice", "righteousness", "underworld", "difficult-father" if False else "rejected-by-parent", "loyal-sibling"],
    ["death", "dharma", "justice"])
fig("Kubera", "hindu", "deity", ["Kubera", "Kuvera", "Vaiśravaṇa"], ["kubera", "kuvera", "vESravaRa", "Danada", "DanADipa", "yakzarAj", "rAjarAja", "naravAhana"],
    ["prosperity", "lost-kingdom", "brother-feud", "loyalty", "wealth-and-loss"], ["wealth", "treasure", "king"])
fig("Kāmadeva", "hindu", "deity", ["Kāma", "Kāma-deva", "Kāmadeva", "the god of love", "Madana", "Manmatha"],
    ["kAma", "kAmadeva", "madana", "manmaTa", "kandarpa", "manasija", "anaNga", "smara", "puzpaDanvan", "ratipati", "makaraDvaja", "mInaketana", "manoja", "manoBava"],
    ["divine-love", "beauty", "self-sacrifice", "rebirth", "tragic-death", "ideal-couple", "separation-from-beloved"],
    ["love", "desire", "beauty", "flowers", "spring"])
fig("Rati", "hindu", "goddess", ["Rati"], ["rati", "kAmapriyA"], ["devoted-spouse", "separation-from-beloved", "grief", "patience-in-adversity", "beauty", "ideal-couple"],
    ["love", "beauty", "desire"])
fig("Garuḍa", "hindu", "being", ["Garuḍa"], ["garuqa", "tArkzya", "vEnateya", "suparRa", "KageSa", "pakzirAja", "garutmat"],
    ["devoted-to-mother", "rescue", "strength", "speed", "slavery", "liberator", "servant-devotee"], ["eagle", "bird", "speed", "strength"])
fig("Śeṣa", "hindu", "being", ["Śeṣa", "Ananta", "Ādiśeṣa"], ["Seza", "ananta", "AdiSeza", "SezanAga"], ["service", "devotion", "patience", "long-life"], ["serpent", "infinite"])
fig("Dhanvantari", "hindu", "deity", ["Dhanvantari"], ["Danvantari"], ["healing", "miraculous-birth"], ["health", "nectar"])
fig("Vyāsa", "hindu", "sage", ["Vyāsa", "Vedavyāsa", "Kṛṣṇa Dvaipāyana", "Bādarāyaṇa"], ["vyAsa", "vedavyAsa", "bAdarAyaRa", "dvEpAyana"],
    ["learning", "great-teacher", "birth-secret", "long-life", "dark-complexion", "poetry", "single-parent"], ["knowledge", "veda", "poet"])
fig("Vālmīki", "hindu", "sage", ["Vālmīki"], ["vAlmIki"], ["redemption", "rise-from-humble-origins", "poetry", "austerity", "great-teacher", "foster-parents"],
    ["poet", "wisdom"])
fig("Nārada", "hindu", "sage", ["Nārada"], ["nArada"], ["music", "messenger", "mischief", "devotion", "wandering", "curse", "lifelong-celibacy"],
    ["music", "devotion"])
fig("Agastya", "hindu", "sage", ["Agastya"], ["agastya", "kumBayoni", "kalaSaja"], ["great-teacher", "migration", "austerity", "ideal-couple", "miracles"],
    ["wisdom", "star" if False else "stars"])
fig("Vasiṣṭha", "hindu", "sage", ["Vasiṣṭha"], ["vasizWa"], ["great-teacher", "forgiveness", "lost-children", "grief", "patience", "rivalry", "ideal-couple"],
    ["wisdom", "teacher"])
fig("Viśvāmitra", "hindu", "sage", ["Viśvāmitra", "Viśvā-mitra"], ["viSvAmitra", "kOSika", "gADija"],
    ["rivalry", "austerity", "transformation", "pride-and-fall", "great-teacher", "rise-from-humble-origins" if False else "renunciation", "wrath", "curses-others"],
    ["wisdom", "fierce"])
fig("Arundhatī", "hindu", "heroine", ["Arundhatī"], ["arunDatI"], ["fidelity", "devoted-spouse", "ideal-couple"], ["stars", "purity"])
fig("Anasūyā", "hindu", "heroine", ["Anasūyā"], ["anasUyA"], ["chastity-tested", "fidelity", "motherhood", "miracles"], ["purity"])
fig("Dhruva", "hindu", "hero", ["Dhruva"], ["Druva"], ["rejected-by-parent", "difficult-father", "austerity", "steadfast-faith", "boon", "long-life", "kingship"],
    ["steadfast", "stars"])
fig("Prahlāda", "hindu", "hero", ["Prahlāda"], ["prahlAda"], ["difficult-father", "steadfast-faith", "persecution", "devotion", "rescue", "test-of-faith"],
    ["devotion", "faith", "joy"])
fig("Mārkaṇḍeya", "hindu", "sage", ["Mārkaṇḍeya"], ["mArkaRqeya"], ["defies-death", "devotion", "long-life", "early-death"], ["immortal", "devotion"])
fig("Bhagīratha", "hindu", "king", ["Bhagīratha"], ["BagIraTa"], ["austerity", "hard-work", "great-vow", "liberation", "steadfast-faith"], ["river", "steadfast"])
fig("Hariścandra", "hindu", "king", ["Hariścandra"], ["hariScandra"], ["truthfulness", "keeps-promises", "trials", "lost-kingdom", "slavery", "lost-children", "restoration", "test-of-faith"],
    ["truth", "king"])
fig("Nala", "hindu", "king", ["Nala"], ["nala"], ["gambling", "lost-kingdom", "separation-from-beloved", "transformation", "restoration", "love-marriage"], ["king", "horse"])
fig("Damayantī", "hindu", "heroine", ["Damayantī"], ["damayantI"], ["self-choice-marriage", "abandoned-by-spouse", "separation-from-beloved", "fidelity", "wisdom", "restoration"],
    ["beauty", "love", "devotion"])
fig("Śakuntalā", "hindu", "heroine", ["Śakuntalā"], ["SakuntalA"], ["abandoned-at-birth", "foster-parents", "love-marriage", "curse", "abandoned-by-spouse", "single-parent", "restoration"],
    ["love", "bird", "nature"])
fig("Duṣyanta", "hindu", "king", ["Duṣyanta", "Duḥṣanta"], ["duzyanta", "duHzanta"], ["love-marriage", "curse", "abandoned-spouse", "repentance", "restoration", "kingship"], ["king"])
fig("Pārijāta", "hindu", "being", ["Pārijāta"], ["pArijAta", "pArijAtaka"],
    ["wish-fulfilling", "heavenly", "generosity", "heart-to-give", "fragrance", "night-blooming", "contested-prize", "jealousy", "descent-from-heaven"],
    ["heavenly-tree", "flowers", "wish-fulfilling", "generosity", "fragrance"])
fig("Kalpavṛkṣa", "hindu", "being", ["Kalpavṛkṣa"], ["kalpavfkza", "kalpadruma", "kalpataru", "surataru", "mandAra"],
    ["wish-fulfilling", "heavenly", "generosity", "heart-to-give"], ["heavenly-tree", "wish-fulfilling", "generosity"])
fig("Kāmadhenu", "hindu", "being", ["Kāmadhenu", "Surabhi", "Nandinī"], ["kAmaDenu", "suraBi", "nandinI"],
    ["wish-fulfilling", "nurturing", "motherly-love", "generosity", "contested-prize"], ["cow", "wish-fulfilling", "abundance", "mother"])
fig("Manu", "hindu", "sage", ["Manu", "Vaivasvata"], ["manu", "vEvasvata", "svAyamBuva"], ["founder", "law-giver", "rescue", "lineage"], ["dharma", "father"])
fig("Dakṣa", "hindu", "king", ["Dakṣa"], ["dakza"], ["arrogance", "difficult-father", "pride-and-fall", "transformation", "many-children"], ["creator"])
fig("Aditi", "hindu", "goddess", ["Aditi"], ["aditi"], ["motherhood", "many-children", "protective-parent", "infinite" if False else "motherly-love"], ["mother", "infinite", "sky"])
fig("Uṣas", "hindu", "goddess", ["Uṣas"], ["uzas"], ["new-beginnings", "beauty"], ["dawn", "light", "beauty"])
fig("Vāsuki", "hindu", "being", ["Vāsuki"], ["vAsuki"], ["self-sacrifice", "service", "poison"if False else "devotion"], ["serpent"])
fig("Manasā", "hindu", "goddess", ["the goddess Manasā", "Manasā"], ["manasA"], ["rejected-by-parent", "difficult-marriage", "abandoned-by-spouse", "healing", "wrath", "outsider"],
    ["serpent", "health", "poison"])
fig("Viśvakarman", "hindu", "deity", ["Viśva-karman", "Viśvakarman"], ["viSvakarman"], ["creation", "temple-builder", "kingdom-builder"], ["art", "creator"])
fig("Aśvins", "hindu", "deity", ["Aśvin"], ["aSvin", "nAsatya", "dasra"], ["healing", "twins", "rescue", "speed"], ["health", "horse", "dawn"])
fig("Ādi Śaṅkara", "hindu", "saint", ["Ādi Śaṅkara", "Śaṃkarācārya"], ["SaMkarAcArya"], ["great-teacher", "renunciation", "devoted-to-mother", "early-death", "learning", "founder", "wandering"],
    ["knowledge", "teacher", "one"])
fig("Guru", "hindu", "sage", ["Guru"], [], ["great-teacher", "wisdom"], ["teacher"])

# ---------------------------------------------------------------- Hindu: Mahābhārata
fig("Arjuna", "hindu", "hero", ["Arjuna", "Pārtha", "Dhanaṃjaya"], ["arjuna", "pArTa", "DanaMjaya", "kOnteya", "savyasAcin", "guqAkeSa", "kirIwin", "SvetavAhana", "bIBatsu", "vijaya", "jizRu", "PalguRa"],
    ["archer", "warrior-hero", "exile", "friendship", "devoted-disciple", "dharma-dilemma", "several-spouses", "curse", "victory", "grief", "teacher-and-student", "humility"],
    ["warrior", "bow", "white"])
fig("Yudhiṣṭhira", "hindu", "king", ["Yudhiṣṭhira", "Dharmarāja", "Ajātaśatru"], ["yuDizWira", "ajAtaSatru", "DarmaputrA" if False else "Darmaputra"],
    ["truthfulness", "righteousness", "gambling", "exile", "lost-kingdom", "restoration", "dharma-dilemma", "grief", "patience", "kingship", "test-of-faith"],
    ["dharma", "truth", "king"])
fig("Bhīma", "hindu", "hero", ["Bhīma", "Bhīma-sena", "Bhīmasena", "Vṛkodara"], ["BIma", "BImasena", "vfkodara"],
    ["strength", "warrior-hero", "exile", "protective-parent", "revenge", "loyal-sibling", "love-marriage", "wrath"], ["strength", "wind", "warrior"])
fig("Nakula", "hindu", "hero", ["Nakula"], ["nakula"], ["beauty", "loyal-sibling", "exile", "twins"], ["beauty", "horse"])
fig("Sahadeva", "hindu", "hero", ["Saha-deva", "Sahadeva"], ["sahadeva"], ["wisdom", "loyal-sibling", "exile", "twins", "vow-of-silence"], ["wisdom", "stars"])
fig("Draupadī", "hindu", "heroine", ["Draupadī", "Pāñcālī", "Kṛṣṇā", "Yājñasenī"], ["drOpadI", "pAYcAlI", "yAjYasenI", "kfzRA"],
    ["miraculous-birth", "several-spouses", "public-humiliation", "injustice-suffered", "exile", "revenge", "lost-children", "courage", "devotion", "rescue", "difficult-marriage", "dark-complexion"],
    ["fire", "courage", "queen"])
fig("Kuntī", "hindu", "heroine", ["Kuntī", "Pṛthā"], ["kuntI", "pfTA"], ["birth-secret", "abandoned-at-birth" if False else "lost-children", "single-parent", "boon", "grief", "patience-in-adversity", "motherhood", "foster-parents"],
    ["mother", "patience"])
fig("Karṇa", "hindu", "hero", ["Karṇa", "Rādheya", "Vasuṣeṇa"], ["karRa", "rADeya", "vasuzeRa", "vEkartana", "sUtaputra", "aNgarAja"],
    ["abandoned-at-birth", "foster-parents", "birth-secret", "generosity", "heart-to-give", "loyal-friend", "loyal-to-wrong-side", "unrecognised-merit",
     "curse", "tragic-death", "outsider", "rise-from-humble-origins", "brother-feud", "archer", "public-humiliation"],
    ["generosity", "warrior", "sun", "bow"])
fig("Bhīṣma", "hindu", "hero", ["Bhīṣma", "Devavrata", "Gāṅgeya"], ["BIzma", "devavrata", "gANgeya", "SAntanava"],
    ["great-vow", "lifelong-celibacy", "self-sacrifice", "duty-over-happiness", "loyal-to-wrong-side", "boon", "tragic-death", "long-life", "grief", "keeps-promises"],
    ["steadfast", "warrior", "wisdom"])
fig("Droṇa", "hindu", "sage", ["Droṇa", "Droṇācārya"], ["droRa", "droRAcArya"], ["great-teacher", "poverty", "revenge", "loyal-to-wrong-side", "deceived", "tragic-death", "protective-parent"],
    ["teacher", "bow"])
fig("Ekalavya", "hindu", "hero", ["Ekalavya"], ["ekalavya"], ["devoted-disciple", "outsider", "self-sacrifice", "injustice-suffered", "archer"], ["bow", "devotion"])
fig("Abhimanyu", "hindu", "hero", ["Abhimanyu"], ["aBimanyu"], ["early-death", "tragic-death", "courage", "warrior-hero", "learning" if False else "unrecognised-merit"], ["warrior", "courage"])
fig("Vidura", "hindu", "sage", ["Vidura"], ["vidura"], ["wisdom", "counsellor", "outsider", "righteousness", "loyalty"], ["wisdom", "dharma"])
fig("Gāndhārī", "hindu", "heroine", ["Gāndhārī"], ["gAnDArI"], ["devoted-spouse", "great-vow", "lost-children", "grief", "curses-others", "many-children", "blindness"], ["devotion"])
fig("Dhṛtarāṣṭra", "hindu", "king", ["Dhṛtarāṣṭra"], ["DftarAzwra"], ["blindness", "protective-parent", "lost-children", "grief", "kingship"], ["king"])
fig("Duryodhana", "hindu", "hero", ["Duryodhana", "Suyodhana"], ["duryoDana", "suyoDana"], ["jealousy", "rivalry", "arrogance", "pride-and-fall", "loyal-friend", "tragic-death", "brother-feud"], ["king", "warrior"])
fig("Aśvatthāman", "hindu", "hero", ["Aśvatthāman"], ["aSvatTAman"], ["curse", "revenge", "long-life", "wrath", "loneliness"], ["warrior"])
fig("Subhadrā", "hindu", "heroine", ["Subhadrā"], ["suBadrA"], ["eloped", "love-marriage", "lost-children", "grief", "loyal-sibling"], ["auspicious"])
fig("Uttarā", "hindu", "heroine", ["Uttarā"], ["uttarA"], ["early-death" if False else "grief", "motherhood", "rescue"], ["beauty"])
fig("Śikhaṇḍin", "hindu", "hero", ["Śikhaṇḍin"], ["SiKaRqin", "SiKaRqI"], ["rebirth", "revenge", "transformation", "outsider"], ["warrior"])
fig("Ambā", "hindu", "heroine", ["Ambā"], [], ["bride-stolen", "public-humiliation", "revenge", "austerity", "rebirth"], [])
fig("Satyavatī", "hindu", "heroine", ["Satyavatī"], ["satyavatI"], ["birth-secret", "rise-from-humble-origins", "fragrance", "single-parent"], ["fragrance"])
fig("Pāṇḍu", "hindu", "king", ["Pāṇḍu"], ["pARqu"], ["curse", "childless", "renunciation", "tragic-death", "several-spouses"], ["king", "white"])
fig("Parīkṣit", "hindu", "king", ["Parīkṣit", "Parikṣit"], ["parIkzit"], ["rescue", "curse", "early-death" if False else "tragic-death", "devotion", "kingship"], ["king"])
fig("Sudāmā", "hindu", "hero", ["Sudāman", "Kucela"], ["sudAman", "kucela"], ["poverty", "friendship", "loyal-friend", "humility", "restoration"], ["friend", "devotion"])

# ---------------------------------------------------------------- Rāmāyaṇa others
fig("Rāvaṇa", "hindu", "demon", ["Rāvaṇa", "Daśagrīva", "Laṅkeśa"], ["rAvaRa", "daSagrIva", "daSAnana", "laNkeSa", "daSakaRWa"],
    ["arrogance", "pride-and-fall", "devotion", "learning", "bride-stolen" if False else "kidnapped", "boon", "tragic-death", "lost-kingdom", "music"],
    ["demon", "king", "knowledge", "fierce"])
fig("Vibhīṣaṇa", "hindu", "hero", ["Vibhīṣaṇa"], ["viBIzaRa"], ["righteousness", "brother-feud", "outsider", "devotion", "long-life", "kingship"], ["dharma", "devotion"])
fig("Sugrīva", "hindu", "king", ["Sugrīva", "Su-grīva"], ["sugrIva"], ["exile", "brother-feud", "friendship", "restoration", "kingship", "loyalty"], ["monkey", "friend"])
fig("Vālin", "hindu", "king", ["Vālin", "Vāli"], ["vAlin"], ["brother-feud", "strength", "tragic-death", "pride-and-fall"], ["monkey", "strength"])
fig("Jaṭāyu", "hindu", "being", ["Jaṭāyu"], ["jawAyu"], ["self-sacrifice", "rescue", "courage", "loyalty"], ["bird", "courage"])
fig("Śabarī", "hindu", "saint", ["Śabarī"], ["SabarI"], ["devotion", "patience", "outsider", "humility", "hospitality"], ["devotion", "patience"])
fig("Ahalyā", "hindu", "heroine", ["Ahalyā"], ["ahalyA"], ["deceived", "curse", "redemption", "loneliness", "patience-in-adversity", "difficult-marriage"], ["beauty", "patience"])
fig("Mandodarī", "hindu", "heroine", ["Mandodarī"], ["mandodarI"], ["devoted-spouse", "fidelity", "grief", "wisdom", "difficult-marriage"], ["queen", "beauty"])
fig("Janaka", "hindu", "king", ["Janaka"], ["janaka", "videha"], ["wisdom", "ideal-ruler", "foster-parents", "renunciation"], ["king", "wisdom", "father"])

# ---------------------------------------------------------------- Jain
fig("Mahāvīra", "jain", "saint", ["Mahā-vīra", "Mahāvīra", "Vardhamāna", "Jina", "Jaina"], ["mahAvIra", "varDamAna", "vIra", "jina", "sanmati"],
    ["renunciation", "asceticism", "enlightenment", "nonviolence", "omniscience", "great-teacher", "austerity", "patience-in-adversity"],
    ["liberation", "peace", "courage"])
fig("Ṛṣabha", "jain", "saint", ["Ṛṣabha", "Ādinātha"], ["fzaBa", "fzaBanATa", "AdinATa"], ["founder", "renunciation", "kingship", "great-teacher"], ["first", "bull"])
fig("Pārśva", "jain", "saint", ["Pārśva", "Pārśvanātha"], ["pArSva", "pArSvanATa"], ["renunciation", "compassion", "patience-in-adversity", "rescue"], ["serpent", "peace"])
fig("Neminātha", "jain", "saint", ["Neminātha", "Ariṣṭanemi"], ["neminATa", "arizwanemi"], ["renunciation", "compassion", "abandoned-spouse", "nonviolence"], ["compassion"])

# ---------------------------------------------------------------- Sikh
fig("Guru Nanak", "sikh", "guru", ["Nānak", "Guru Nanak"], ["nAnaka"], ["founder", "great-teacher", "long-journey", "equality", "hymns", "devotion", "wandering"], ["teacher", "one", "truth"])
fig("Guru Angad", "sikh", "guru", ["Angad"], [], ["devoted-disciple", "service", "learning", "humility"], ["teacher"])
fig("Guru Amar Das", "sikh", "guru", ["Amar Das"], [], ["service", "community-kitchen", "equality", "humility", "devoted-disciple"], ["teacher"])
fig("Guru Ram Das", "sikh", "guru", ["Ram Das"], [], ["kingdom-builder", "temple-builder", "service", "hymns", "humility"], ["teacher"])
fig("Guru Arjan", "sikh", "guru", ["Arjan"], [], ["martyrdom", "martyr-for-faith", "hymns", "temple-builder", "patience-in-adversity"], ["teacher", "courage"])
fig("Guru Hargobind", "sikh", "guru", ["Hargobind"], [], ["warrior-saint", "imprisonment", "rescue", "courage"], ["warrior", "teacher"])
fig("Guru Har Rai", "sikh", "guru", ["Har Rai"], [], ["compassion", "healing", "nonviolence"], ["compassion"])
fig("Guru Har Krishan", "sikh", "guru", ["Har Krishan"], [], ["healing", "early-death", "compassion", "service"], ["health", "youth"])
fig("Guru Tegh Bahadur", "sikh", "guru", ["Tegh Bahadur"], [], ["martyrdom", "martyr-for-faith", "self-sacrifice", "courage", "protection"], ["courage", "sword"])
fig("Guru Gobind Singh", "sikh", "guru", ["Gobind Singh"], [], ["warrior-saint", "khalsa", "lost-children", "martyrdom", "poetry", "founder", "courage", "self-sacrifice"],
    ["warrior", "courage", "teacher"])
fig("Panj Pyare", "sikh", "saint", ["Panj Pyare"], [], ["self-sacrifice", "devotion", "khalsa", "courage", "equality"], ["courage", "devotion", "beloved"])

# ---------------------------------------------------------------- Islam
fig("Muhammad", "muslim", "prophet", ["Muhammad", "Mohammed", "Ahmad", "Mustafa"], [],
    ["seal-of-prophets", "prophet-of-god", "orphan-prophet", "orphan", "merchant", "divine-revelation", "migration", "persecution", "leadership", "mercy",
     "ideal-couple", "victory", "truthfulness"], ["prophet-name", "praise", "truth"])
fig("Ibrahim", "muslim", "prophet", ["Ibrahim", "Abraham"], [], ["father-of-nations", "test-of-faith", "sacrifice-of-son", "migration", "steadfast-faith", "hospitality", "covenant", "born-late", "faith-in-god", "temple-builder"],
    ["faith", "father", "friend"])
fig("Ismail", "muslim", "prophet", ["Ismail", "Ishmael"], [], ["obedience", "self-sacrifice", "test-of-faith", "patience", "migration", "founder"], ["patience", "faith"])
fig("Musa", "muslim", "prophet", ["Musa", "Moses"], [], ["liberator", "law-giver", "abandoned-at-birth", "foster-parents", "exile", "divine-revelation", "miracles", "long-journey", "leadership"],
    ["leadership", "dharma", "prophet-name"])
fig("Isa", "muslim", "prophet", ["Isa", "Jesus"], [], ["virgin-birth", "miracles", "healing", "compassion", "prophet-of-god"], ["compassion", "health", "prophet-name"])
fig("Maryam", "muslim", "saint", ["Maryam", "Mary"], [], ["virgin-birth", "motherhood", "purity" if False else "chastity-tested", "patience-in-adversity", "devotion", "chosen"],
    ["purity", "mother", "devotion"])
fig("Yusuf", "muslim", "prophet", ["Yusuf", "Joseph"], [], ["betrayed-by-kin", "sibling-rivalry", "slavery", "imprisonment", "dreams", "beauty", "forgiveness", "rise-from-humble-origins", "chastity-tested", "restoration"],
    ["beauty", "patience", "forgiveness"])
fig("Yaqub", "muslim", "prophet", ["Yaqub", "Jacob"], [], ["sibling-rivalry", "grief", "patience-in-adversity", "lost-children", "restoration", "many-children", "father-of-nations"], ["patience", "father"])
fig("Nuh", "muslim", "prophet", ["Nuh", "Noah"], [], ["rescue", "steadfast-faith", "patience", "lost-children", "new-beginnings", "covenant"], ["patience", "faith"])
fig("Adam", "muslim", "prophet", ["Adam"], [], ["creation", "fall-from-high-position", "repentance", "forgiveness", "founder", "ideal-couple"], ["first", "father", "earth"])
fig("Hawwa", "muslim", "saint", ["Hawwa", "Eve"], [], ["creation", "motherhood", "fall-from-high-position", "repentance"], ["mother", "first"])
fig("Dawud", "muslim", "prophet", ["Dawud", "David"], [], ["kingship", "music", "hymns", "warrior-hero", "repentance", "rise-from-humble-origins", "shepherd"], ["king", "music", "beloved"])
fig("Sulayman", "muslim", "prophet", ["Sulayman", "Solomon", "Suleiman"], [], ["wisdom-king", "kingship", "temple-builder", "prosperity", "justice"], ["wisdom", "king", "peace"])
fig("Ayyub", "muslim", "prophet", ["Ayyub", "Job"], [], ["patience-in-adversity", "illness", "test-of-faith", "lost-children", "restoration", "steadfast-faith"], ["patience", "faith"])
fig("Yunus", "muslim", "prophet", ["Yunus", "Jonah"], [], ["repentance", "rescue", "test-of-faith", "forgiveness"], ["patience"])
fig("Zakariya", "muslim", "prophet", ["Zakariya", "Zechariah", "Zachariah"], [], ["born-late", "childless", "devotion", "martyrdom"], ["devotion"])
fig("Yahya", "muslim", "prophet", ["Yahya", "John the Baptist"], [], ["born-late", "martyrdom", "asceticism", "lifelong-celibacy", "righteousness"], ["purity", "life" if False else "holy"])
fig("Harun", "muslim", "prophet", ["Harun", "Aaron"], [], ["loyal-sibling", "eloquence", "counsellor", "service"], ["speech"])
fig("Idris", "muslim", "prophet", ["Idris", "Enoch"], [], ["learning", "patience", "long-life"], ["knowledge"])
fig("Hud", "muslim", "prophet", ["Hud"], [], ["prophet-of-god", "persecution", "steadfast-faith"], ["faith"])
fig("Salih", "muslim", "prophet", ["Salih"], [], ["prophet-of-god", "persecution", "miracles"], ["virtue" if False else "dharma"])
fig("Shuayb", "muslim", "prophet", ["Shuayb", "Jethro"], [], ["justice", "eloquence", "prophet-of-god"], ["justice"])
fig("Luqman", "muslim", "sage", ["Luqman"], [], ["wisdom", "great-teacher", "rise-from-humble-origins"], ["wisdom"])
fig("Khadija", "muslim", "saint", ["Khadija", "Khadijah"], [], ["first-believer", "merchant", "devoted-spouse", "ideal-couple", "generosity", "wealth-and-loss"], ["wealth", "devotion"])
fig("Fatima", "muslim", "saint", ["Fatima", "Fatimah", "Zahra"], [], ["people-of-the-house", "devoted-to-father", "early-death", "motherhood", "patience-in-adversity", "grief", "poverty"],
    ["purity", "light", "mother"])
fig("Ali", "muslim", "saint", ["Ali"], [], ["people-of-the-house", "courage", "wisdom", "warrior-hero", "justice", "martyrdom", "loyalty", "first-believer"], ["courage", "wisdom", "lion"])
fig("Hasan", "muslim", "saint", ["Hasan", "Hassan"], [], ["people-of-the-house", "peace-making" if False else "forgiveness", "martyrdom", "generosity"], ["beauty", "peace"])
fig("Husayn", "muslim", "saint", ["Husayn", "Hussain", "Husain"], [], ["people-of-the-house", "battle-of-karbala", "martyrdom", "martyr-for-faith", "self-sacrifice", "courage", "lost-children", "injustice-suffered"],
    ["courage", "beauty"])
fig("Zaynab", "muslim", "saint", ["Zaynab", "Zainab"], [], ["battle-of-karbala", "courage", "eloquence", "grief", "imprisonment", "patience-in-adversity"], ["courage"])
fig("Aisha", "muslim", "saint", ["Aisha", "Aishah", "Ayesha"], [], ["learning", "great-teacher", "devoted-spouse", "chastity-tested", "eloquence"], ["knowledge", "life" if False else "long-life"])
fig("Abu Bakr", "muslim", "saint", ["Abu Bakr", "Abubakar"], [], ["first-believer", "loyal-friend", "generosity", "leadership", "truthfulness"], ["friend", "truth"])
fig("Umar", "muslim", "saint", ["Umar", "Omar"], [], ["conversion", "justice", "leadership", "martyrdom"], ["justice", "long-life"])
fig("Uthman", "muslim", "saint", ["Uthman", "Usman", "Osman"], [], ["generosity", "modesty" if False else "humility", "martyrdom", "learning"], ["generosity"])
fig("Bilal", "muslim", "saint", ["Bilal"], [], ["slavery", "persecution", "steadfast-faith", "rise-from-humble-origins", "liberation", "music"], ["voice" if False else "speech", "faith"])
fig("Hamza", "muslim", "saint", ["Hamza", "Hamzah"], [], ["courage", "warrior-hero", "martyrdom", "conversion"], ["lion", "courage"])
fig("Jibril", "muslim", "being", ["Jibril", "Gabriel"], [], ["messenger", "divine-revelation"], ["messenger" if False else "divine"])
fig("Mikail", "muslim", "being", ["Mikail", "Michael"], [], ["protection", "nurturing"], ["protector"])
fig("Imams", "muslim", "saint", ["Imam"], [], ["people-of-the-house", "learning", "persecution", "martyrdom"], ["knowledge"])

# ---------------------------------------------------------------- Bible (names also used by Christians and Jews)
fig("Jesus", "christian", "prophet", ["Jesus", "Christ", "Emmanuel", "Immanuel"], [],
    ["virgin-birth", "miracles", "healing", "great-teacher", "compassion", "betrayal", "crucifixion", "resurrection", "self-sacrifice", "forgiveness", "persecution"],
    ["saviour" if False else "protector", "compassion", "love"])
fig("Mary", "christian", "saint", ["Mary", "Miriam", "Maria"], [], ["virgin-birth", "motherhood", "grief", "devotion", "chosen", "humility", "faith-in-god"], ["mother", "purity", "beloved"])
fig("Joseph (NT)", "christian", "saint", ["Joseph of Nazareth"], [], ["foster-parents", "protective-parent", "dreams", "migration", "humility", "fidelity"], ["father", "protector"])
fig("Abraham", "jewish", "prophet", ["Abraham", "Abram"], [], ["father-of-nations", "covenant", "migration", "test-of-faith", "sacrifice-of-son", "born-late", "hospitality", "faith-in-god"], ["father", "faith"])
fig("Sarah", "jewish", "heroine", ["Sarah", "Sarai"], [], ["childless", "born-late", "motherhood", "migration", "jealousy", "beauty"], ["mother", "queen", "beauty"])
fig("Isaac", "jewish", "prophet", ["Isaac"], [], ["born-late", "miraculous-birth", "sacrifice-of-son", "obedience", "twins", "deceived"], ["joy", "laughter" if False else "joy"])
fig("Rebecca", "jewish", "heroine", ["Rebecca", "Rebekah"], [], ["hospitality", "twins", "deceiver", "migration", "favouritism" if False else "protective-parent"], ["beauty"])
fig("Jacob", "jewish", "prophet", ["Jacob", "Israel"], [], ["sibling-rivalry", "deceiver", "exile", "hard-work", "several-spouses", "dreams", "transformation", "many-children", "grief", "father-of-nations"],
    ["father"])
fig("Rachel", "jewish", "heroine", ["Rachel"], [], ["love-marriage", "childless", "co-wife-rivalry", "early-death", "motherhood", "beauty"], ["beauty", "love"])
fig("Leah", "jewish", "heroine", ["Leah"], [], ["unrequited-love", "co-wife-rivalry", "many-children", "patience"], ["mother"])
fig("Joseph", "jewish", "prophet", ["Joseph"], [], ["betrayed-by-kin", "sibling-rivalry", "slavery", "imprisonment", "dreams", "forgiveness", "rise-from-humble-origins", "restoration", "wisdom"],
    ["wisdom", "forgiveness", "abundance"])
fig("Moses", "jewish", "prophet", ["Moses"], [], ["abandoned-at-birth", "foster-parents", "liberator", "law-giver", "exile", "long-journey", "divine-revelation", "leadership", "miracles", "outsider"],
    ["leadership", "dharma"])
fig("Aaron", "jewish", "prophet", ["Aaron"], [], ["loyal-sibling", "eloquence", "moral-failure", "repentance", "service"], ["speech", "holy"])
fig("Miriam", "jewish", "heroine", ["Miriam"], [], ["loyal-sibling", "music", "dance", "illness", "rescue"], ["music", "water"])
fig("Joshua", "jewish", "hero", ["Joshua"], [], ["leadership", "warrior-hero", "victory", "loyalty", "faith-in-god"], ["protector", "warrior"])
fig("Ruth", "jewish", "heroine", ["Ruth"], [], ["loyalty", "migration", "widowhood" if False else "grief", "outsider", "love-marriage", "devoted-to-mother", "restoration"], ["friend", "devotion"])
fig("Naomi", "jewish", "heroine", ["Naomi"], [], ["grief", "lost-children", "migration", "restoration"], ["joy"])
fig("Deborah", "jewish", "heroine", ["Deborah"], [], ["leadership", "wisdom", "justice", "warrior-hero", "prophecy"], ["bee", "leadership"])
fig("Samuel", "jewish", "prophet", ["Samuel"], [], ["born-late", "devotion", "prophecy", "great-teacher"], ["devotion"])
fig("Hannah", "jewish", "heroine", ["Hannah", "Anna"], [], ["childless", "born-late", "devotion", "faith-in-god", "motherhood"], ["grace", "devotion"])
fig("David", "jewish", "king", ["David"], [], ["shepherd", "rise-from-humble-origins", "warrior-hero", "kingship", "music", "hymns", "friendship", "moral-failure", "repentance", "lost-children", "grief"],
    ["king", "music", "beloved"])
fig("Solomon", "jewish", "king", ["Solomon"], [], ["wisdom-king", "temple-builder", "prosperity", "several-spouses", "kingship", "pride-and-fall"], ["wisdom", "peace", "king"])
fig("Elijah", "jewish", "prophet", ["Elijah", "Elias"], [], ["prophecy", "miracles", "persecution", "wandering", "loneliness"], ["fire", "faith"])
fig("Isaiah", "jewish", "prophet", ["Isaiah"], [], ["prophecy", "eloquence", "divine-revelation"], ["protector"])
fig("Jeremiah", "jewish", "prophet", ["Jeremiah"], [], ["prophecy", "grief", "persecution", "imprisonment", "loneliness"], ["faith"])
fig("Daniel", "jewish", "prophet", ["Daniel"], [], ["exile", "dreams", "wisdom", "test-of-faith", "rescue", "steadfast-faith"], ["justice", "wisdom"])
fig("Esther", "jewish", "heroine", ["Esther", "Hadassah"], [], ["orphan", "foster-parents", "courage", "rescue", "beauty", "kingship", "self-sacrifice"], ["stars", "queen", "courage"])
fig("Job", "jewish", "prophet", ["Job"], [], ["patience-in-adversity", "trials", "lost-children", "illness", "test-of-faith", "restoration"], ["patience"])
fig("Jonah", "jewish", "prophet", ["Jonah"], [], ["rebellion", "repentance", "rescue", "forgiveness"], ["bird"])
fig("Noah", "jewish", "prophet", ["Noah"], [], ["rescue", "faith-in-god", "covenant", "new-beginnings"], ["peace"])
fig("Eve", "jewish", "heroine", ["Eve"], [], ["creation", "fall-from-high-position", "motherhood"], ["mother", "first"])
fig("Adam (Bible)", "jewish", "hero", ["Adam"], [], ["creation", "fall-from-high-position", "founder"], ["earth", "first"])
fig("Samson", "jewish", "hero", ["Samson"], [], ["strength", "betrayal", "deceived", "tragic-death", "self-sacrifice", "great-vow"], ["strength", "sun"])
fig("Elizabeth", "christian", "saint", ["Elizabeth", "Elisabeth"], [], ["born-late", "childless", "motherhood", "faith-in-god"], ["holy" if False else "faith"])
fig("John the Baptist", "christian", "saint", ["John the Baptist"], [], ["asceticism", "martyrdom", "prophecy", "born-late"], ["grace"])
fig("Peter", "christian", "apostle", ["Peter", "Simon Peter"], [], ["apostle", "denial-and-return", "martyrdom", "leadership", "founder"], ["rock" if False else "steadfast"])
fig("Paul", "christian", "apostle", ["Paul", "Saul of Tarsus"], [], ["conversion", "missionary", "imprisonment", "persecution", "martyrdom", "learning"], ["humility"])
fig("John", "christian", "apostle", ["John"], [], ["apostle", "evangelist", "exile", "long-life", "loyal-friend", "divine-love"], ["grace", "love"])
fig("Thomas", "christian", "apostle", ["Thomas"], [], ["apostle", "doubt", "missionary", "martyrdom", "migration"], ["twins" if False else "faith"])
fig("Matthew", "christian", "apostle", ["Matthew"], [], ["apostle", "evangelist", "conversion", "outsider"], ["gift" if False else "grace"])
fig("Mark", "christian", "apostle", ["Mark"], [], ["evangelist", "missionary"], ["warrior"])
fig("Luke", "christian", "apostle", ["Luke"], [], ["evangelist", "healing", "learning"], ["light"])
fig("Andrew", "christian", "apostle", ["Andrew"], [], ["apostle", "missionary", "martyrdom", "loyal-sibling"], ["courage", "strength"])
fig("James", "christian", "apostle", ["James"], [], ["apostle", "martyrdom", "loyal-sibling"], ["faith"])
fig("Stephen", "christian", "saint", ["Stephen"], [], ["martyrdom", "forgiveness", "eloquence"], ["crown"])
fig("Mary Magdalene", "christian", "saint", ["Mary Magdalene", "Magdalene"], [], ["redemption", "devotion", "loyalty", "grief"], ["devotion"])
fig("Martha", "christian", "saint", ["Martha"], [], ["hospitality", "service", "loyal-sibling"], ["leadership"])
fig("Lazarus", "christian", "saint", ["Lazarus"], [], ["brought-back-from-death", "illness", "friendship"], ["grace"])
fig("Gabriel", "christian", "being", ["Gabriel"], [], ["messenger", "divine-revelation"], ["strength", "divine"])
fig("Michael", "christian", "being", ["Michael"], [], ["protection", "warrior-hero", "victory"], ["protector", "warrior"])
fig("Raphael", "christian", "being", ["Raphael"], [], ["healing", "protection", "long-journey"], ["health"])

# ---------------------------------------------------------------- Parsi / Zoroastrian
fig("Zarathustra", "parsi", "prophet", ["Zarathustra", "Zoroaster", "Zarathushtra"], [], ["founder", "divine-revelation", "good-thoughts", "persecution"], ["light", "truth"])
fig("Ahura Mazda", "parsi", "deity", ["Ahura Mazda", "Ormazd"], [], ["creation", "wisdom", "good-thoughts"], ["wisdom", "light", "creator"])
fig("Mithra", "parsi", "deity", ["Mithra", "Mehr", "Meher"], [], ["truthfulness", "keeps-promises", "friendship", "justice"], ["sun", "friend", "truth"])
fig("Anahita", "parsi", "deity", ["Anahita", "Nahid"], [], ["purification", "fertility", "healing", "rivers"], ["water", "purity"])
fig("Jamshed", "parsi", "king", ["Jamshid", "Jamshed", "Yima"], [], ["kingship", "prosperity", "pride-and-fall", "fall-from-high-position", "new-beginnings"], ["king", "light"])
fig("Rustam", "parsi", "hero", ["Rustam", "Rostam"], [], ["warrior-hero", "strength", "tragic-death", "lost-children", "grief"], ["strength", "warrior"])
fig("Cyrus", "parsi", "king", ["Cyrus", "Kourosh"], [], ["kingdom-builder", "liberator", "justice", "kingship"], ["sun", "king"])
fig("Darius", "parsi", "king", ["Darius", "Dariush"], [], ["kingship", "kingdom-builder", "law-giver"], ["king"])
