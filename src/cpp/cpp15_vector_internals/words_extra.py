# cpp15 pronunciation rules, applied before src/common/words.py
EXTRA = [
    (r"\bshrink_to_fit\b", "shrink to fit"),
    (r"\bpush_backs?\b", lambda m: "push back" + ("s" if m.group(0).endswith("s") else "")),
    (r"\bemplace_back\b", "emplace back"),
    (r"\berase_if\b", "erase if"),
    (r"\bnoexcept\b", "no except"),
    (r"\bmemmove\b", "mem move"),
    (r"\bmalloc\b", "mal lock"),
    (r"\bsizeof\b", "size of"),
    (r"\bcppreference\b", "C P P reference"),
    (r"\bcpp06\b", "C P P zero six"),
    (r"\bG\+\+", "G plus plus"),
    (r"\bglibcxx\b", "G lib C X X"),
    (r"\bASan\b", "A San"),
    (r"\bVPS\b", "V P S"),
    (r"\b7 2 b 0\b", "seven two B zero"),
    (r"\bvalue-initialized\b", "value initialized"),
]
