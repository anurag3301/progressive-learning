# wordlist.py: a tiny guess generator, words times habits (crypto09).
# Real attackers start from passwords leaked before; this list is hand-written.
WORDS = """password welcome dragon monkey football sunshine princess shadow master
summer winter spring autumn london berlin delhi mumbai coffee cookie tiger
hello secret computer internet linux ubuntu ferris rocket batman superman
charlie jordan michael jessica ashley daniel thomas andrea flower orange
banana pepper ginger cheese silver golden purple hunter soccer cricket
guitar pianist pirate wizard phoenix falcon eagle panther""".split()

LEET = str.maketrans("aeios", "43105")


def guesses():
    """Most common habits first: plain, Capital, digits, years, '!' and leet."""
    endings = [""] + [str(n) for n in range(1000)] + [str(y) for y in range(1950, 2030)]
    for end in endings:
        for mark in ("", "!"):
            for w in WORDS:
                for form in (w, w.capitalize(), w.translate(LEET)):
                    yield form + end + mark


if __name__ == "__main__":
    all_ = list(guesses())
    print(f"{len(WORDS)} words give {len(all_)} guesses, for example:")
    print("  " + "  ".join(all_[i] for i in (0, 1, 2, 170, 40000, 200000, 340000)))
