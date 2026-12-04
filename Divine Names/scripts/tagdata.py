"""Tag vocabulary for the Name finder.

CONCEPTS: meaning tags. Each line: id | label | parent | English words (regex) that, found in the
dictionary meaning of a name or of one of its members, give the tag. A tag with a parent also counts as
its parent (choosing "Flowers" finds lotus, jasmine, champak ... names).
Words are matched at word starts in Monier-Williams / Apte / Wiktionary / Easton glosses.
"""

GROUPS = {
    "divine": "Divine & spiritual", "power": "Power & leadership", "wisdom": "Wisdom & learning",
    "prosperity": "Prosperity & fortune", "love": "Love & relationships", "beauty": "Beauty & arts",
    "joy": "Joy & peace", "light": "Light, sky & cosmos", "nature": "Nature", "animals": "Animals & birds",
    "plants": "Plants & flowers", "water": "Water & rivers", "earth": "Earth, mountains & places",
    "virtue": "Virtues & character", "strength": "Strength & courage", "fierce": "Fierce, dark or sad",
    "story": "Life story", "figure": "Deities & figures", "family": "Family & lineage", "time": "Time & seasons",
    "astro": "Stars & planets", "faith": "Faith & community", "origin": "Language of origin",
    "usage": "Usage", "body": "Form & body", "sound": "Sound & music", "role": "Role & calling",
    "ritual": "Worship & ritual", "wealth": "Treasures & materials",
}

# id | label | parent | regex
CONCEPT_TEXT = r"""
# ---- divine
divine|Divine, godly|divine|\bgod(s|ly|dess)?\b|\bdivine|\bdeity|\bheavenly|\bcelestial
supreme-being|Supreme being|divine|\bsupreme\b|\bhighest\b|\bparamount|\babsolute\b
creator|Creator|divine|\bcreat(or|ing|ion)|\bmaker\b|\bproduc(er|ing) the world
preserver|Preserver, sustainer|divine|\bpreserv|\bsustain|\bsupport(er|ing) (of )?the (world|universe)
destroyer-of-worlds|Dissolver of the world|divine|\bdestroy(er|ing) (of )?the (world|universe)|\bdissolution
all-pervading|All-pervading, universal|divine|\ball-pervad|\bomnipresent|\buniversal|\bwhole world|\buniverse
omniscient|All-knowing|wisdom|\bomniscient|\ball-knowing|\bknowing all
immortal|Immortal, eternal|divine|\bimmortal|\beternal|\beverlasting|\bundying|\bimperishable|\bdeathless
self-born|Self-born|divine|\bself-(born|existent|create)
heaven|Heaven|divine|\bheaven\b|\bparadise|\bsvarga|\bthe sky-world
gods|Gods (devas)|divine|\bthe gods\b|\bdeva\b
grace|Grace, blessing|divine|\bgrace\b|\bblessing|\bfavour|\bboon|\bbenediction
blessing|Blessed, fortunate|prosperity|\bblessed|\bfortunate|\blucky
mantra|Sacred word, mantra|ritual|\bmantra|\bsacred (word|text|formula)|\bspell\b|\bincantation|\bom\b|\boṃ
veda|Veda, scripture|wisdom|\bveda|\bscripture|\bsacred knowledge|\bśruti|\bholy book|\bqur.?an|\btorah|\bgospel
sacrifice-ritual|Sacrifice (yajña), ritual|ritual|\bsacrific|\byajña|\boblation|\bofferings?\b|\brite\b|\britual
worship|Worship, devotion|ritual|\bworship|\badoration|\bhonour(ed|ing)|\brevered|\bvenerat|\bpraise
devotion|Devotion (bhakti)|virtue|\bdevot|\bbhakti|\bfaithful|\bloyal
liberation|Liberation, salvation|divine|\bliberat|\bsalvation|\bmokṣa|\bnirvāṇa|\bemancipat|\bfreedom from
yoga|Yoga, meditation|divine|\byoga|\bmeditat|\bcontemplat|\bascetic|\bausterit|\bpenance|\btapas
purity|Purity|virtue|\bpure\b|\bpurity|\bpurif|\bholy|\bstainless|\bspotless|\bclean\b|\bimmaculate
holy|Holy, sacred|divine|\bholy\b|\bsacred|\bhallowed|\bsaint
auspicious|Auspicious|prosperity|\bauspicious|\bpropitious|\bfavourable|\bgood (fortune|luck|sign|omen)|\bmaṅgala|\bśubha|\bkalyāṇa
truth|Truth|virtue|\btruth|\btrue\b|\breal(ity)?\b|\bsincer|\bveracious|\bsatya
dharma|Righteousness (dharma)|virtue|\bright(eous)?\b|\bvirtu(e|ous)|\bdharma|\bduty|(?<!-in-)\blaw\b|\bjust\b|\bjustice|\bmoral
compassion|Compassion, mercy|virtue|\bcompassion|\bmerc(y|iful)|\bpity|\bkind(ly|ness|-hearted|-natured)\b|\bkind(,| and\b| to\b)|\bclemen|\bgentle|\bbenevolen|\bgracious
peace|Peace, calm|joy|\bpeace|\bcalm|\btranquil|\bserene|\bquiet|\bśānti|\bshalom|\bsalam
joy|Joy, delight|joy|\bjoy|\bdelight|\bglad|\bhapp(y|iness)|\bbliss|\brejoic|\bmirth|\bpleasure|\bcheer
bliss|Bliss (ānanda)|joy|\bbliss|\bānanda|\becstasy|\bbeatitude
contentment|Contentment|joy|\bcontent(ed|ment)\b|\bsatisf|\bfulfil
hope|Hope, wish|joy|\bhope|\bwish|\bdesire|\blonging for|\baspiration
victory|Victory|power|\bvictor|\bconquer|\bwin(ning|ner)?\b|\btriumph|\bjaya\b|\bvanquish|\bsubdu
fame|Fame, glory|power|\bfame|\bfamous|\bglor(y|ious)|\brenown|\bcelebrated|\billustrious|\bpraise
honour|Honour, respect|power|\bhonour|\bhonor|\brespect|\besteem|\bdignit|\bnoble
leadership|Leadership, lordship|power|\blord\b|\blords\b|\bruler|\bchief|\bleader|\bmaster\b|\bhead of|\bsovereign|\bcommander|\bking of
king|King, royal|power|\bking|\broyal|\bmonarch|\bemperor|\bprince\b|\brāja|\bsultan|\bmalik
queen|Queen, princess|power|\bqueen|\bprincess|\bempress|\brānī|\brajñī
protector|Protector, guardian|power|\bprotect|\bguard|\bdefend|\bshelter|\brefuge|\bsaviou?r|\bkeeper|\bpreserver
lord-of|Lord of ...|leadership|\blord of|\bmaster of|\bruler of|\bking of
warrior|Warrior, hero|strength|\bwarrior|\bhero|\bfighter|\bsoldier|\bchampion|\bwar\b|\bbattle|\bvīra
courage|Courage, bravery|strength|\bbrave|\bcourag|\bvalour|\bvaliant|\bbold|\bdaring|\bfearless|\bintrepid|\bheroic
strength|Strength, might|strength|\bstrength|\bstrong|\bmight|\bpowerful|\bvigour|\bforce\b|\benergy|\bpotent|\bbala\b
steadfast|Firmness, steadfastness|virtue|\bfirm\b|\bsteadfast|\bsteady|\bstable|\bimmovable|\bconstant|\bfixed|\bresolute|\bunshak
patience|Patience, forbearance|virtue|\bpatien|\bforbear|\bendur(ance|ing)|\bperseveran|\bsabr
discipline|Discipline, self-control|virtue|\bself-control|\bdisciplin|\brestrain|\bcontroll(ed|ing) (the )?(senses|mind)|\bsubdu(ed|ing) (the )?senses|\bdama\b
humility|Humility|virtue|\bhumil|\bhumble|\bmodest|\bmeek
generosity|Generosity, giving|virtue|\bgenero|\bliberal\b|\bbountiful|\bbounty|\bmunificen|\bgiv(er|ing)\b|\bdonor|\bcharit
wish-fulfilling|Wish-fulfilling|prosperity|\bwish-(fulfill|grant|yield)|\bgranting (all )?(wishes|desires)|\bfulfill?ing (all )?(wishes|desires)|\bkalpa-?(vṛkṣa|druma|taru)|\bkāmadhenu|\bcintāmaṇi
gratitude|Gratitude|virtue|\bgrat(eful|itude)|\bthankful|\bshukr
forgiveness|Forgiveness|virtue|\bforgiv|\bpardon|\bremission
faith|Faith, trust|virtue|\bfaith|\btrust|\bbelie(f|ver)|\bīmān|\bśraddhā
wisdom|Wisdom|wisdom|\bwis(e|dom)|\bsage\b|\bsagacious|\bprudent|\bjudicious|\bintelligen|\bclever|\bprajñā
knowledge|Knowledge, learning|wisdom|\bknowledge|\blearn(ed|ing)|\bscholar|\beducat|\bvidyā|\bjñāna|\bscience
intellect|Intellect, mind|wisdom|\bintellect|\bunderstanding|\bbuddhi|\bintelligence|\breason\b|\bthought
memory|Memory, remembrance|wisdom|\bmemory|\bremembr|\bsmṛti|\bsimran|\bdhikr
speech|Speech, eloquence|wisdom|\bspeech|\beloquen|\bvoice|\bword\b|\bspeak|\bvāc|\btalk|\blanguage
teacher|Teacher, guide|role|\bteacher|\bpreceptor|\bguru|\bguide|\binstructor|\bmentor|\bācārya
poet|Poet, poetry|beauty|\bpoe(t|try|m)|\bverse|\bkavi|\bsong-?writer
art|Arts, skill|beauty|\bart\b|\barts\b|\bskil|\bartist|\bcraft|\bexpert|\bdexterous
music|Music, melody|sound|\bmusic|\bmelod|\bsong|\bsing(er|ing)?\b|\btune|\brāga|\bvīṇā|\blute|\bflute|\bharmon
dance|Dance|beauty|\bdanc|\bnṛtya|\bnāṭya
sound|Sound, voice|sound|\bsound|\bnoise|\broar|\bthunder|\bvoice|\becho|\bresound
beauty|Beauty, charm|beauty|\bbeaut|\blovely|\bhandsome|\bpretty|\bcharm|\bgraceful|\bfair\b|\belegant|\bsplendid|\bexquisite
attractive|Captivating, enchanting|beauty|\bcaptivat|\benchant|\bfascinat|\bbewitch|\bcharming|\bdelighting the mind|\bmanohara|\bmohana
fragrance|Fragrance|beauty|\bfragran|\bscent|\bperfum|\bodour|\bsweet-smelling|\baroma
sweetness|Sweetness|beauty|\bsweet|\bhoney|\bnectar|\bmadhu
gentle|Gentle, tender|virtue|\bgentle|\btender|\bsoft\b|\bmild\b|\bdelicate|\bkind(ly|ness|-hearted)\b|\bkind(,| and\b| to\b)
youth|Youth|body|\byouth|\byoung\b|\bjuvenile|\bkumāra|\byuva
child|Child, son, daughter|family|\bchild|\bson\b|\bdaughter|\boffspring|\bboy\b|\bgirl\b|\binfant|\bbaby
mother|Mother, motherhood|family|\bmother|\bmaternal|\bmātā|\bamb[āa]\b
father|Father|family|\bfather|\bpaternal|\bpitā|\bprogenitor|\bpatriarch
husband|Husband|family|\bhusband|\bspouse|\bconsort
wife|Wife|family|\bwife|\bspouse|\bconsort
friend|Friend, friendship|love|\bfriend|\bcompanion|\bally\b|\bcomrade|\bmitra|\bsakhā
love|Love, affection|love|\blov(e|ed|ing|er)\b|\baffection|\bdear\b|\bbeloved|\bdarling|\bfond|\bprema|\bpriya|\bpreet|\bḥabīb|\bmuḥabbat
beloved|Beloved|love|\bbeloved|\bdear(est)?\b|\bdarling|\bfavourite|\bcherished|\bvallabha
devoted-love|Devoted, longing love|love|\blonging|\byearning|\bpining|\bviraha
desire|Desire, passion|love|\bdesire|\bpassion|\blust|\bkāma\b|\bwish
light|Light, radiance|light|\blight\b|\bluminous|\bradian|\bbright|\bbrillian|\bshin(e|ing)|\bresplend|\beffulgen|\blustre|\bsplendour|\bglow|\bjyoti|\bnūr|\bnoor
lamp|Lamp, flame|light|\blamp|\bflame|\bdīpa|\bcandle|\blantern
fire|Fire|light|\bfire\b|\bflame|\bagni\b|\bblaz|\bburn(ing)?\b|\bheat\b|\bignit
sun|Sun|light|\bsun\b|\bsolar|\bsūrya|\bsun-god|\bday-?maker|\bthe orb of day
moon|Moon|light|\bmoon|\blunar|\bcandra|\bsoma\b|\bcrescent|\bśaśin|\bthe orb of night
stars|Stars|light|\bstar\b|\bstars\b|\bstellar|\basteris|\bconstellation|\bnakṣatra|\btārā\b
dawn|Dawn, morning|time|\bdawn|\bmorning|\bdaybreak|\buṣas|\bsunrise|\baurora
evening|Evening, twilight|time|\bevening|\btwilight|\bdusk|\bsandhyā|\bsunset
night|Night|time|\bnight|\bnocturnal|\bdarkness of night|\brajanī|\bniśā
sky|Sky, space|light|\bsky|\bheaven(s)?\b|\bfirmament|\bether|\bspace\b|\batmosphere|\bākāśa|\bgagana
cloud|Cloud, rain|nature|\bcloud|\brain\b|\braining|\bshower|\bmonsoon|\bmegha
lightning|Lightning|light|\blightning|\bthunderbolt|\bflash\b|\bvajra|\bvidyut
wind|Wind, air, breath|nature|\bwind\b|\bbreeze|\bair\b|\bvāyu|\bbreath|\bprāṇa|\bgale
rays|Rays|light|\bray\b|\brays\b|\bbeam|\bkiraṇa|\baṃśu
gold|Gold|wealth|\bgold|\bgolden|\bhiraṇya|\bsuvarṇa|\bkanaka|\bdhahab|\bzar\b
jewel|Jewel, gem|wealth|\bjewel|\bgem\b|\bgems\b|\bpearl|\bruby|\bdiamond|\bemerald|\bsapphire|\bcoral|\bratna|\bmaṇi\b|\bpreciou
wealth|Wealth, riches|prosperity|\bwealth|\briches|\brich\b|\btreasur|\bprosper|\bopulen|\babundan|\bfortune|\bdhana|\bnidhi|\bsampad|\bvasu
treasure|Treasure|wealth|\btreasur|\bnidhi|\bhoard|\bstore of
abundance|Abundance, plenty|prosperity|\babundan|\bplent|\bample|\bfull\b|\bfullness|\bcomplete|\bperfect|\bpūrṇa
fertility|Fertility, harvest|prosperity|\bfertil|\bharvest|\bgrain|\bcorn\b|\bfruitful|\bcrop|\bfood\b|\bnourish
health|Health, healing|virtue|\bhealth|\bheal(er|ing)?\b|\bcure|\bmedicin|\bremed|\bwell-?being|\bsound in body
long-life|Long life|virtue|\blong life|\blongevity|\blong-lived|\bāyus|\bchirañjīvī|\bdīrgha
nature|Nature|nature|\bnature\b|\bnatural
flowers|Flowers|plants|\bflower|\bblossom|\bbloom|\bpuṣpa|\bkusuma|\bgul\b
lotus|Lotus, water-lily|flowers|\blotus|\bwater-lily|\bpadma|\bkamala|\butpala|\bpaṅkaja|\baravinda|\bnelumbium|\bnymphaea
jasmine|Jasmine|flowers|\bjasmin|\bmallikā|\bmālatī|\bjūthikā|\byūthikā|\bkunda\b|\bvāsantī|\bnavamallikā
champak|Champak|flowers|\bcampaka|\bchampak|\bmichelia
rose|Rose|flowers|\brose\b|\bgulāb|\bward\b
basil|Holy basil (tulasī)|plants|\btulasī|\btulsi|\bbasil|\bocimum
trees|Trees|plants|\btree\b|\btrees\b|\bvṛkṣa|\bforest tree|\bficus|\bbanyan|\baśvattha|\bpīpal|\basoka|\baśoka
heavenly-tree|Heavenly tree (pārijāta, kalpa)|plants|\bpārijāta|\bkalpa-?(vṛkṣa|druma|taru)|\bmandāra|\bsantāna|\bharicandana|\btree of paradise|\bcoral tree|\berythrina
forest|Forest, woods|nature|\bforest|\bwood(s|land)\b|\bgrove|\bvana\b|\bjungle|\bkānana
creeper|Creeper, vine|plants|\bcreeper|\bvine|\blatā|\bvallī|\bclimbing plant
leaves|Leaf, sprout, bud|plants|\bleaf|\bleaves|\bsprout|\bbud\b|\bshoot\b|\bpallava|\bkisalaya|\btender twig|\bblade of grass
fruit|Fruit|plants|\bfruit|\bmango|\bphala|\bpomegranate|\bberry
sandal|Sandalwood|plants|\bsandal|\bcandana|\bchandan
grass|Sacred grass (kuśa, dūrvā)|plants|\bkuśa\b|\bdūrvā|\bdarbha|\bgrass
water|Water|water|\bwater|\baqua|\bjala\b|\bnīra|\bvāri|\bdew\b|\bdrop\b|\bdrops\b
river|River|water|\briver|\bstream|\bnadī|\bganges|\bgaṅgā|\byamunā|\bsarasvatī|\bkāverī|\bnarmadā|\bgodāvarī|\bflowing
ocean|Ocean, sea|water|\bocean|\bsea\b|\bseas\b|\bsamudra|\bsāgara|\bmarine|\bbahr
lake|Lake, pond|water|\blake|\bpond|\bpool|\bsaras\b|\btank\b|\bmānasa
wave|Wave|water|\bwave|\bbillow|\btaraṅga|\būrmi|\blahar
nectar|Nectar (amṛta)|divine|\bnectar|\bamṛta|\bambrosia|\bsudhā|\bpīyūṣa|\bkawthar
earth|Earth, land|earth|\bearth\b|\bland\b|\bsoil|\bground|\bpṛthivī|\bbhū\b|\bbhūmi|\bdharā|\bvasudhā|\bworld\b
mountain|Mountain, rock|earth|\bmountain|\bhill|\bpeak|\brock\b|\bgiri\b|\bparvata|\bhimālaya|\bhimavat|\bmeru|\bkailāsa|\bśaila|\bjabal
world|World, worlds|earth|\bworld|\buniverse|\bthree worlds|\bloka\b|\bjagat|\bbhuvana|\bcosmos|\bʿālam
city|City, place|earth|\bcity|\btown|\bpura\b|\bnagara|\bcapital|\bkingdom|\bcountry|\bland of|\bdistrict
pilgrimage|Holy place, pilgrimage|earth|\bpilgrim|\btīrtha|\bsacred place|\bholy place|\bshrine|\bkāśī|\bvārāṇasī|\bayodhyā|\bmathurā|\bdvārakā|\bvṛndāvana|\bmecca|\bmedina|\bjerusalem|\bzion
home|Home, abode|earth|\babode|\bdwelling|\bhome\b|\bhouse|\bresidence|\bseat of|\bnilaya|\bālaya|\bvāsa\b
animals|Animals|animals|\banimal|\bbeast|\bcreature
lion|Lion|animals|\blion|\bsiṃha|\bkesarin|\bmṛgendra|\basad\b|\bhaider|\bḥaydar
tiger|Tiger|animals|\btiger|\bvyāghra|\bśārdūla
elephant|Elephant|animals|\belephant|\bgaja\b|\bhastin|\bkarin|\bkuñjara|\bairāvata|\bvāraṇa
horse|Horse|animals|\bhorse|\bsteed|\baśva|\bturaga|\bhaya\b|\bvājin
cow|Cow, bull|animals|\bcow\b|\bcows\b|\bcattle|\bkine\b|\bbull\b|\bgo\b|\bgau\b|\bnandin|\bvṛṣabha|\bkāmadhenu|\bsurabhi
deer|Deer, antelope|animals|\bdeer|\bantelope|\bfawn\b(?!-colou?r)|\bgazelle|\bmṛga\b|\bhariṇa|\bkuraṅga|\bghazal
serpent|Serpent, nāga|animals|\bserpent|\bsnake|\bnāga\b|\bsarpa|\bcobra|\bvāsuki|\bśeṣa\b|\bananta\b|\btakṣaka|\bhooded
bird|Bird|animals|\bbird|\bfowl|\bwinged|\bpakṣin|\bdvija\b|\bavian
swan|Swan|animals|\bswan|\bgoose\b|\bhaṃsa
peacock|Peacock|animals|\bpeacock|\bpeahen|\bmayūra|\bśikhin|\bbarhin
cuckoo|Cuckoo, koel|animals|\bcuckoo|\bkokila|\bkoel|\bpika\b
parrot|Parrot|animals|\bparrot|\bśuka\b|\bkīra\b
eagle|Eagle, Garuḍa|animals|\beagle|\bgaruḍa|\bfalcon|\bhawk|\bsuparṇa|\bvulture
bee|Bee|animals|\bbee\b|\bbees\b|\bbhramara|\bbhṛṅga|\bmadhukara|\bmadhupa|\bhoney-maker
fish|Fish|animals|\bfish|\bmatsya|\bmīna\b|\bmakara
monkey|Monkey|animals|\bmonkey|\bape\b|\bvānara|\bkapi\b|\bplavaga
form|Form, embodiment|body|\bform\b|\bshape|\bembodi|\bincarnat|\bappearance|\bimage of|\bfigure|\bavatāra|\brūpa\b|\bmūrti
eyes|Eyes|body|\beye|\beyed\b|\bnetra|\blocana|\bnayana|\bakṣa\b|\bglance|\bgaze|\bsight
face|Face|body|\bface|\bfaced\b|\bcountenance|\bmukha|\bvadana|\bānana
hands|Hands, arms|body|\bhands?\b|\bhand-|\barm\b|\barms\b|\bhanded|\barmed with|\bbāhu|\bbhuja
hair|Hair, locks|body|\bhair|\blocks\b|\bbraid|\btress|\bkeśa|\bjaṭā|\bcurl
heart|Heart, mind|body|\bheart|\bhṛd|\bhṛdaya|\bmind\b|\bmanas|\bsoul\b|\bdil\b|\bqalb
self|Soul, self|divine|\bsoul\b|\bself\b|\bspirit\b|\bātman|\bjīva\b|\brūḥ
crown|Crown, crest|body|\bcrown|\bcrest|\bdiadem|\bmukuṭa|\bmauli|\bśekhara|\bcūḍā|\btaj\b
ornament|Ornament, jewellery|beauty|\bornament|\bdecorat|\badorn|\bbracelet|\banklet|\bnecklace|\bgarland|\bearring|\bjewell?ery|\bbhūṣaṇa|\bmālā
garland|Garland|beauty|\bgarland|\bwreath|\bmālā\b|\bsraj
weapon|Weapon|strength|\bweapon|\bsword|\bbow\b|\barrow|\bdiscus|\bmace|\bspear|\btrident|\baxe\b|\bthunderbolt|\bastra\b|\bśastra|\bcakra\b|\btriśūla|\bpināka|\bśārṅga
conch|Conch|ritual|\bconch|\bśaṅkha|\bpāñcajanya
banner|Banner, emblem|power|\bbanner|\bflag|\bstandard\b|\bemblem|\bdhvaja|\bketu\b|\bketana
chariot|Chariot, vehicle|power|\bchariot|\bvehicle|\bcar\b|\bratha\b|\bmount\b|\bvāhana
sword|Sword|strength|\bsword|\bkhaḍga|\basi\b|\bsabre|\bsaif|\bkirpan|\bkṛpāṇa
bow|Bow, archery|strength|\bbow\b|\barcher|\bbowman|\bdhanus|\bdhanvin|\bkodaṇḍa|\bgāṇḍīva|\bśārṅga
time|Time|time|\btime\b|\bkāla\b|\bepoch|\bage\b|\bera\b|\byuga|\bmoment
seasons|Seasons|time|\bseason|\bṛtu\b
spring|Spring (vasanta)|time|\bspring\b|\bvasanta|\bmadhumāsa|\bbahār
rainy-season|Rainy season|time|\brainy season|\bvarṣā|\bmonsoon|\bprāvṛṣ
autumn|Autumn (śarad)|time|\bautumn|\bśarad\b
winter|Winter|time|\bwinter|\bhemanta|\bśiśira|\bcold season
summer|Summer|time|\bsummer|\bgrīṣma|\bhot season
new|New, fresh|time|\bnew\b|\bfresh|\bnovel|\bnava\b|\bnūtana
first|First, beginning|time|\bfirst|\bbeginning|\borigin|\bprimeval|\bprimal|\bādi\b|\bforemost|\bawwal
victory-over-evil|Victory over evil|story|\bslay(er|ing|s)?\b|\bslew\b|\bkill(er|ing|ed)? (the )?(demon|asura|rākṣasa)|\bdestroyer of (the )?(demon|asura|daitya)|\benemy of\b|\bfoe of\b
slayer-of-demons|Slayer of demons|story|\bslay(er|ing)?\b.*\b(demon|asura|daitya|dānava|rākṣasa)|\b(demon|asura|daitya|rākṣasa)-?(slayer|killer|destroyer)|\bmardinī|\bghna\b|\bsūdana|\bari\b
remover-of-ills|Remover of sorrow and sin|virtue|\bremov(er|ing) (of )?(sin|sorrow|pain|fear|evil|obstacle|misery|distress|suffering)|\bdestroy(er|ing) (of )?(sin|sorrow|pain|fear|evil|obstacle|misery|distress|suffering)|\bnāśana|\bnāśinī|\bharaṇa\b
obstacle-remover|Remover of obstacles|virtue|\bobstacle|\bvighna|\bimpediment
fearless|Fearlessness|strength|\bfearless|\bwithout fear|\babhaya|\bundaunted|\bdauntless
fierce|Fierce, formidable|fierce|\bfierce|\bterribl|\bformidable|\bdreadful|\bfearful|\bfrightful|\bhorrible|\bawful|\bghora|\bugra|\bbhīma\b|\braudra|\bbhairava|\bcaṇḍa\b|\bvehement|\bviolent
wrath|Wrath, anger|fierce|\bwrath|\banger|\bangry|\brage|\bfury|\bfurious|\bkrodha|\bmanyu\b|\bpassionate
death|Death, the end|fierce|\bdeath|\bdying|\bdie\b|\bmortal|\bmṛtyu|\byama\b|\bantaka|\bdestroyer of life|\bend of (the )?world|\bcremation|\bburning-ground|\bśmaśāna|\bcorpse
destruction|Destruction|fierce|\bdestruct(?!ion of (sin|sorrow|pain|fear|evil|obstacle|misery|distress|suffering|enem|demon|foe))|\bdestroy(er|ing)?\b(?! (of )?(all )?(sin|sorrow|pain|fear|evil|obstacle|misery|distress|suffering|enem|demon|foe|the demon|the asura))|\bannihilat|\bruin|\bpralaya|\bsaṃhāra|\bdevastat
demon|Demon, asura|fierce|\bdemon|\basura\b|\bdaitya|\bdānava|\brākṣasa|\bpiśāca|\bgoblin|\bfiend|\bimp\b|\bdevil|\bshaitan|\bjinn
poison|Poison|fierce|\bpoison|\bvenom|\bviṣa\b|\btoxic|\bhālāhala
sorrow|Sorrow, grief|fierce|\bsorrow|\bgrief|\bgriev|\bsad\b|\bsadness|\bmourn|\bweep|\btears|\blament|\bmisery|\bśoka|\bduḥkha|\bsuffer
darkness|Darkness, gloom|fierce|\bdarkness|\bgloom|\bobscur|\btamas\b|\bshadow
dark-complexion|Dark, dusky complexion|beauty|\bdark-(blue|coloured|complexioned|hued|skinned)|\bdark (blue|colou?r|complexion)|\bdusky|\bblack\b|\bdark\b|\bśyāma
white|White, fair, silvery|beauty|\bwhite|\bsnow-white|\bsilvery?\b|\bśveta|\bśukla|\bdhavala
illusion|Illusion, magic|fierce|\billusion|\bmāyā|\bmagic|\bdeception|\bsorcer|\bwitchcraft|\benchantress
war|War, battle|fierce|\bwar\b|\bbattle|\bfight|\bcombat|\bconflict|\bsaṃgrāma|\braṇa\b|\byuddha|\bjihad
mystery|Mystery, secret|divine|\bmyster|\bsecret|\bhidden|\bconceal|\bguhya|\binvisible|\bunseen|\bbāṭin
unknowable|Unknowable, beyond form|divine|\bunknow|\bincomprehens|\binconceiv|\bformless|\bunmanifest|\bavyakta|\bnirguṇa|\bbeyond (the )?(senses|thought|qualities)
infinite|Infinite, endless|divine|\binfinite|\bendless|\bboundless|\bunlimited|\bananta\b|\bimmeasurable|\binnumerable|\bwithout end
one|One, unique|divine|\bthe one\b(?! who)|\bunique|\bsole\b|\bwithout a second|\badvaita|\bwāḥid|\baḥad|\bone and only|\bthe only one
# ---- added
day|Day, daylight|time|\bday\b|\bdaylight|\bdivasa|\bdina\b
refuge|Refuge, shelter|protector|\brefuge|\bshelter|\basylum|\bśaraṇa
excellence|Best, excellent|virtue|\bbest\b|\bexcellen|\bforemost|\bchief of|\beminent|\bsuperior|\bpre-eminent|\bfinest
bearer|Bearer, holder|power|\bbear(er|ing)\b|\bholder|\bholding|\bwielding|\bcarrying
born-of|Born of …|family|\bborn (of|from|in)\b|\bsprung from|\bproduced from|\barising from|\boffspring of
lineage|Descendant, lineage|family|\bdescendant|\blineage|\bfamily of|\bscion|\bpatronymic
gift-of-god|Gift of God|divine|\bgift(ed)? (of|from) (god|the gods|heaven)|\bgiven by (god|the gods)|\bgod-given|\bgod (has|is) gracious|\bgift\b|\bgifted
garment|Garment, clothing|beauty|\bgarment|\bcloth(ed)?\b|\bclad\b|\brobe|\bvesture|\battire|\bdress
service|Service, servant|virtue|\bservant|\bservice|\bserving|\bsevā|\bseva\b|\battendant
servant-of-god|Servant of God|divine|\bservant of (god|the lord|the merciful|the)\b|\bslave of god|\bʿabd
prophet|Prophet, messenger of God|divine|\bprophet|\bmessenger of god|\bapostle|\bnabī|\brasūl
99-names|Attribute of God (99 names of Allah)|divine|(?!x)x
coolness|Coolness, calm|joy|\bcool(ness|ing)?\b|\bchill|\bśīta
swiftness|Speed, swiftness|strength|\bswift|\bspeed|\bquick|\bfast\b|\brapid|\bfleet
life|Life, living|joy|\blife\b|\bliving\b|\balive|\bjīvana|\bvital
sweet-voice|Sweet voice|sound|\bsweet(-| )(voiced|voice|speech|spoken|toned)|\bmelodious
intelligence|Intelligence, insight|intellect|\binsight|\bperspicac|\bdiscern|\bsharp-witted
vision|Vision, sight|body|\bvision|\bseer\b|\bseeing|\bsight\b|\bvisionary
victory-dharma|Upholder of dharma|dharma|\bupholder|\bprotector of (dharma|righteousness|the law)|\bestablish(er|ing) (of )?(dharma|righteousness)
"""

# Planets, stars and the zodiac: tag id -> (label, Sanskrit words)
ASTRO = {
    "planet-sun": ("Sun (Sūrya, Ravi)", ["sUrya", "ravi", "Aditya", "BAskara", "BAnu", "arka", "divAkara", "mitra", "savitf", "pUzan"]),
    "planet-moon": ("Moon (Candra, Soma)", ["candra", "soma", "indu", "SaSin", "SaSANka", "niSAkara", "himAMSu", "sudhAMSu"]),
    "planet-mars": ("Mars (Maṅgala, Kuja)", ["maNgala", "kuja", "BOma", "aNgAraka", "lohitANga"]),
    "planet-mercury": ("Mercury (Budha)", ["buDa", "sOmya", "rOhiReya"]),
    "planet-jupiter": ("Jupiter (Bṛhaspati, Guru)", ["bfhaspati", "guru", "jIva", "vAcaspati", "surAcArya", "DizaRa"]),
    "planet-venus": ("Venus (Śukra)", ["Sukra", "BArgava", "uSanas", "kavi", "dEtyaguru"]),
    "planet-saturn": ("Saturn (Śani)", ["Sani", "SanEScara", "manda", "sOri", "CAyAsuta", "Cayasuta", "kONa", "Sanescara"]),
    "planet-rahu": ("Rāhu", ["rAhu", "svarBAnu", "tamas", "sEMhikeya"]),
    "planet-ketu": ("Ketu", ["ketu"]),
}
NAKSHATRA = ["aSvinI", "BaraRI", "kfttikA", "rohiRI", "mfgaSiras", "ArdrA", "punarvasu", "puzya", "ASlezA", "maGA",
             "pUrvaPalgunI", "uttaraPalgunI", "hasta", "citrA", "svAti", "viSAKA", "anurADA", "jyezWA", "mUla",
             "pUrvAzAQA", "uttarAzAQA", "SravaRa", "DanizWA", "Satabhizaj", "pUrvaBAdrapadA", "uttaraBAdrapadA", "revatI"]
NAKSHATRA_LABEL = ["Aśvinī", "Bharaṇī", "Kṛttikā", "Rohiṇī", "Mṛgaśiras", "Ārdrā", "Punarvasu", "Puṣya", "Āśleṣā",
                   "Maghā", "Pūrva Phalgunī", "Uttara Phalgunī", "Hasta", "Citrā", "Svātī", "Viśākhā", "Anurādhā",
                   "Jyeṣṭhā", "Mūla", "Pūrvāṣāḍhā", "Uttarāṣāḍhā", "Śravaṇa", "Dhaniṣṭhā", "Śatabhiṣaj",
                   "Pūrva Bhādrapadā", "Uttara Bhādrapadā", "Revatī"]
RASHI = [("meza", "Aries (Meṣa)"), ("vfza", "Taurus (Vṛṣa)"), ("miTuna", "Gemini (Mithuna)"), ("karka", "Cancer (Karka)"),
         ("siMha", "Leo (Siṃha)"), ("kanyA", "Virgo (Kanyā)"), ("tulA", "Libra (Tulā)"), ("vfScika", "Scorpio (Vṛścika)"),
         ("Danus", "Sagittarius (Dhanus)"), ("makara", "Capricorn (Makara)"), ("kumBa", "Aquarius (Kumbha)"),
         ("mIna", "Pisces (Mīna)")]
MONTHS = [("cEtra", "Caitra"), ("vESAKa", "Vaiśākha"), ("jyEzWa", "Jyaiṣṭha"), ("AzAQa", "Āṣāḍha"),
          ("SrAvaRa", "Śrāvaṇa"), ("BAdrapada", "Bhādrapada"), ("ASvina", "Āśvina"), ("kArttika", "Kārttika"),
          ("mArgaSIrza", "Mārgaśīrṣa"), ("pOza", "Pauṣa"), ("mAGa", "Māgha"), ("PAlguna", "Phālguna")]

COMMUNITY = {
    "hindu": "Hindu", "jain": "Jain", "buddhist": "Buddhist", "sikh": "Sikh", "muslim": "Muslim",
    "christian": "Christian", "jewish": "Jewish", "parsi": "Parsi / Zoroastrian", "western": "Western (European)",
}
ORIGIN = {
    "sanskrit": "Sanskrit", "hindi": "Hindi", "punjabi": "Punjabi", "tamil": "Tamil", "telugu": "Telugu",
    "kannada": "Kannada", "malayalam": "Malayalam", "bengali": "Bengali", "marathi": "Marathi", "gujarati": "Gujarati",
    "odia": "Odia", "nepali": "Nepali", "assamese": "Assamese", "pali": "Pali", "arabic": "Arabic", "persian": "Persian",
    "urdu": "Urdu", "turkish": "Turkish", "hebrew": "Hebrew", "aramaic": "Aramaic", "greek": "Greek", "latin": "Latin",
    "syriac": "Syriac", "yiddish": "Yiddish", "avestan": "Avestan / Old Persian", "modern": "Modern coinage",
}
USAGE = {
    "used-abroad": "Used by families in the UK / Canada", "popular-abroad": "Popular in the UK / Canada (100+ babies)",
    "used-in-india": "Common given name in India", "popular-modern": "Popular modern Indian name",
    "sacred-list": "From a sacred name list (sahasranāma, aṣṭottara)", "many-lists": "In many sacred lists (5+)",
    "classical": "Classical (epics, Purāṇas, Vedas)", "rare": "Rare, scholarly", "dictionary-form": "New form: synonym of a known name",
    "unattested": "New form, not found in the texts searched", "easy-abroad": "Easy to say abroad",
    "short-name": "Short (1-2 syllables)", "long-name": "Long (5+ syllables)", "unisex": "Unisex",
    "vedic": "Vedic", "epic": "Mahābhārata / Rāmāyaṇa", "puranic": "Purāṇic", "biblical": "Biblical",
    "quranic": "Qur'ānic / Islamic tradition", "sikh-scripture": "Sikh tradition",
}
