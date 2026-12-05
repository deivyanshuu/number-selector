# Curated name directory

Hand-made lists used by `scripts/build_directory.py` on top of the tagged source data.

## modern_*.txt — names people actually give today

One name per line:

    Name/Other spelling/Other spelling|gender|community|style|meaning|extra

- **gender**: M, F or U (both)
- **community**: one or more of h Hindu, m Muslim, s Sikh, c Christian, j Jain, p Parsi, b Buddhist
- **style**: m modern (common for babies born since about 2005), c classic (well known, older generations)
- **meaning**: the usual meaning. "popularly …" marks a meaning that name books give but the
  dictionaries do not support; "modern coinage" marks a name made up recently.
- **extra** (optional): S also suits a stage or screen name, G also suits a gamer tag

Lines starting with # are comments.

## brand_genres.txt — names for a profession, channel, shop or business

    # Main category
    Sub-genre | names that suit it, comma separated | key words for new combinations | endings

## avoid.txt — words and names never offered as a personal name

    word|reason
