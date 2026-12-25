# crack.py: a dictionary attack on our own invented users (crypto09).
# usage: python3 crack.py plain | salted | scrypt
import hashlib
import sys
import time

from wordlist import guesses

mode = sys.argv[1]
rows = [line.split() for line in open(mode + ".txt")]
start = time.perf_counter()
found, work = {}, 0

if mode == "plain":                         # one hash per guess tests every user at once
    table = {}
    for user, digest in rows:
        table.setdefault(digest, []).append(user)
    for g in guesses():
        work += 1
        for user in table.get(hashlib.sha256(g.encode()).hexdigest(), []):
            found[user] = g
elif mode == "salted":                      # every user needs a run of their own
    for user, salt, digest in rows:
        salt = bytes.fromhex(salt)
        for g in guesses():
            work += 1
            if hashlib.sha256(salt + g.encode()).hexdigest() == digest:
                found[user] = g
                break
else:                                       # the same loop, stopped after 20 seconds
    for user, salt, digest in rows:
        salt = bytes.fromhex(salt)
        t = time.perf_counter()
        for g in guesses():
            if time.perf_counter() - t > 20 / len(rows):
                break
            work += 1
            if hashlib.scrypt(g.encode(), salt=salt, n=2**14, r=8, p=5, dklen=32).hex() == digest:
                found[user] = g
                break

sec = time.perf_counter() - start
for user, *_ in rows:
    print(f"{user:<6} {found.get(user, '(not found)')}")
print(f"{work} guesses hashed in {sec:.2f} s: {work / sec:,.0f} per second")
if mode == "scrypt":
    total = sum(1 for _ in guesses())
    print(f"the full list of {total} guesses would take {total * sec / work / 3600:.1f} hours per user")
