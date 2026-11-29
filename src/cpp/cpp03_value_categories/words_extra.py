# cpp03 pronunciation rules, applied before the shared src/common/words.py rules.
def _pl(word):
    return lambda m: word + ("s" if m.group(0).endswith("s") else "")


EXTRA = [
    (r"(\w)&&", r"\1 ref ref"),
    (r"(\w)&", r"\1 ref"),
    (r"\bglvalues?\b", _pl("G L value")),
    (r"\bprvalues?\b", _pl("P R value")),
    (r"\bxvalues?\b", _pl("X value")),
    (r"\blvalues?\b", _pl("L value")),
    (r"\brvalues?\b", _pl("R value")),
    (r"\bdecltype\b", "decl type"),
    (r"\bcppreference\b", "C P P reference"),
    (r"\bcpp04\b", "C P P zero four"),
    (r"\bCPL\b", "C P L"),
    (r"\bcw\b", "C W"),
]
