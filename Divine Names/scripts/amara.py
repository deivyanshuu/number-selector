"""Amarakośa synonym sets (from ashtadhyayi.com's amara.json).

A synonym set (synset) is a run of words that the Amarakośa gives for one meaning (its 'artha'),
in one verse or in consecutive verses. The homonym section (kāṇḍa 3, varga 3, nānārtha) and the
indeclinables (3.4) and the gender rules (3.5) are not synonym lists, so they are left out.

load() -> list of {"id", "num" (first verse), "verses", "varga", "artha" (Devanagari), "artha_slp",
                   "words": [[slp1_stem, linga], ...]}
linga: P masculine, S feminine, N neuter, V adjective (takes any gender), combinations like PN.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sanskrit import clean

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "sources", "ashtadhyayi", "amara.json")

VARGA = {"1.1": "heaven and gods", "1.2": "sky", "1.3": "directions, clouds, lightning", "1.4": "time, moon, stars",
         "1.5": "mind and thought", "1.6": "speech and sound", "1.7": "music, dance and emotions",
         "1.8": "underworld and serpents", "1.9": "hell", "1.10": "water, ocean, lotus",
         "2.1": "earth", "2.2": "towns", "2.3": "mountains", "2.4": "trees, plants and flowers",
         "2.5": "animals", "2.6": "people and the body", "2.7": "brahmins and ritual",
         "2.8": "kings, war and weapons", "2.9": "trade, farming, metals and gems", "2.10": "labourers and crafts",
         "3.1": "qualities (adjectives)", "3.2": "miscellaneous", "3.3": "words with several meanings",
         "3.4": "indeclinables", "3.5": "gender rules"}

# Devanagari -> SLP1 (inverse of sanskrit.slp1_to_deva)
_C = {"क": "k", "ख": "K", "ग": "g", "घ": "G", "ङ": "N", "च": "c", "छ": "C", "ज": "j", "झ": "J", "ञ": "Y",
      "ट": "w", "ठ": "W", "ड": "q", "ढ": "Q", "ण": "R", "त": "t", "थ": "T", "द": "d", "ध": "D", "न": "n",
      "प": "p", "फ": "P", "ब": "b", "भ": "B", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "S",
      "ष": "z", "स": "s", "ह": "h", "ळ": "L"}
_V = {"अ": "a", "आ": "A", "इ": "i", "ई": "I", "उ": "u", "ऊ": "U", "ऋ": "f", "ॠ": "F", "ऌ": "x", "ए": "e",
      "ऐ": "E", "ओ": "o", "औ": "O"}
_M = {"ा": "A", "ि": "i", "ी": "I", "ु": "u", "ू": "U", "ृ": "f", "ॄ": "F", "ॢ": "x", "े": "e", "ै": "E",
      "ो": "o", "ौ": "O"}


def deva_to_slp1(s):
    s = clean(s)
    out, i = [], 0
    while i < len(s):
        ch = s[i]
        if ch in _C:
            out.append(_C[ch]); nxt = s[i + 1] if i + 1 < len(s) else ""
            if nxt == "्": i += 2; continue
            if nxt in _M: out.append(_M[nxt]); i += 2; continue
            out.append("a"); i += 1; continue
        if ch in _V: out.append(_V[ch])
        elif ch == "ं": out.append("M")
        elif ch == "ः": out.append("H")
        elif ch == "ँ": out.append("~")
        elif ch == "ऽ": out.append("'")
        i += 1
    return "".join(out)


def load():
    data = json.load(open(SRC, encoding="utf-8"))["data"]
    sets, cur = [], None
    for v in data:
        num = v["num"]
        kv = ".".join(num.split(".")[:2])
        if kv in ("3.3", "3.4", "3.5"):
            cur = None; continue
        for w in v["words"]:
            artha = w["artha"]
            if cur and cur["artha"] == artha and cur["varga"] == kv and _adjacent(cur["verses"][-1], num):
                if num not in cur["verses"]: cur["verses"].append(num)
            else:
                cur = {"id": len(sets), "num": num, "verses": [num], "varga": kv, "artha": artha,
                       "artha_slp": deva_to_slp1(artha.split("_")[-1]).rstrip("H"), "words": []}
                sets.append(cur)
            stem = deva_to_slp1(w["word"])
            if [stem, w["linga"]] not in cur["words"]:
                cur["words"].append([stem, w["linga"]])
    return sets


def _adjacent(a, b):
    pa, pb = a.split("."), b.split(".")
    return pa[:2] == pb[:2] and 0 <= int(pb[2]) - int(pa[2]) <= 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    S = load()
    print(len(S), "synsets;", sum(len(s["words"]) for s in S), "words;", sum(1 for s in S if len(s["words"]) > 1), "with 2+ words")
    for s in S:
        if s["num"] in sys.argv[1:]:
            print(s)
