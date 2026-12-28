# linux10 pronunciation rules, applied before src/common/words.py
EXTRA = [
    (r"\bflock\b", "F lock"),
    (r"\bfcntl\b", "F control"),
    (r"\binotify\b", "I notify"),
    # the label A (process A), not the article at the start of a sentence
    (r"\bA\b(?! (moment|lock)\b)", "ay"),
]
