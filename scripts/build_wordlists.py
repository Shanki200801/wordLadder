"""Build the word lists the game ships with.

Usage:
    uv run python scripts/build_wordlists.py path/to/enable1.txt

Writes src/wordladder/data/{valid,profane,known,common}_{n}.txt for n in 4, 5, 6.

- valid:   every ENABLE word of that length, including profanity. Used to accept moves
           when the player has allowed profanity.
- profane: the words in valid that the default, family-friendly dictionary leaves out.
           All other valid words form the default dictionary.
- known:   clean words most people would recognise. Suggested puzzles must have a
           shortest ladder made only of these, and hints use them.
- common:  clean words that are frequent in everyday English (wordfreq).
           Used only for suggested start and end words.

The profanity filter lives in scripts/profanity.txt so the word data can be updated
without touching code.
"""

import sys
from pathlib import Path

from wordfreq import zipf_frequency

LENGTHS = (4, 5, 6)
COMMON_MIN_ZIPF = 3.4  # roughly "seen a few times per million words"
KNOWN_MIN_ZIPF = 2.5
DATA_DIR = Path(__file__).resolve().parent.parent / "src" / "wordladder" / "data"
PROFANITY_FILE = Path(__file__).with_name("profanity.txt")


def profanity() -> set[str]:
    return {
        w.strip().lower()
        for w in PROFANITY_FILE.read_text().splitlines()
        if w.strip() and not w.startswith("#")
    }


def main(enable_path: str) -> None:
    words = {
        w.strip().lower()
        for w in Path(enable_path).read_text().splitlines()
        if w.strip().isalpha()
    }
    blocked = words & profanity()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for n in LENGTHS:
        valid = sorted(w for w in words if len(w) == n)
        profane = sorted(w for w in blocked if len(w) == n)
        clean = [w for w in valid if w not in blocked]
        freq = {w: zipf_frequency(w, "en") for w in clean}
        known = [w for w in clean if freq[w] >= KNOWN_MIN_ZIPF]
        common = [w for w in clean if freq[w] >= COMMON_MIN_ZIPF]
        for name, words_ in (("valid", valid), ("profane", profane), ("known", known), ("common", common)):
            (DATA_DIR / f"{name}_{n}.txt").write_text("\n".join(words_) + "\n")
        print(
            f"{n} letters: {len(valid):>6} valid, {len(profane):>3} profane, "
            f"{len(known):>5} known, {len(common):>5} common"
        )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
