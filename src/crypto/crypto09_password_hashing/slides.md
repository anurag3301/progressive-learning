<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

Linux with Python 3 (only the standard library) and OpenSSL 3. These outputs come from a small VPS: Ubuntu 24.04, **Python 3.12**, **OpenSSL 3.0.13**, 2 vCPU Xeon E5-2680 v4. Timings vary, and salts are random, so your values will differ.

The users, their passwords and the word list are invented. OpenSSL 3.0 has no Argon2 (it came with 3.2), so Argon2 is not run here.

```sh
python3 --version
openssl version
```

```output
Python 3.12.3
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
```

---

## wordlist.py: guesses from habits

A word, a capital, digits or a year, an exclamation mark, a 4 for an a. 58 words are enough for 376188 guesses.

```python wordlist.py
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
```

```sh
python3 wordlist.py
```

```output
58 words give 376188 guesses, for example:
  password  Password  p455w0rd  34gl3  Pianist113!  l1nux573!  Welcome976
```

---

## leak.py: the same users, stored three ways

- `plain.txt`: SHA-256 of the password. `alice` and `carol` share a password, and you can see it.
- `salted.txt`: a random salt per user. `scrypt.txt`: salt and scrypt.

```python leak.py
# leak.py: the same six invented users, stored in three ways (crypto09).
# usage: python3 leak.py    writes plain.txt (unsalted), salted.txt and scrypt.txt
import hashlib
import os

USERS = [("alice", "Summer2024!"), ("bob", "dr4g0n77"), ("carol", "Summer2024!"),
         ("dave", "password"), ("erin", "Phoenix1987"), ("frank", "vT9#qLz2pWx8")]
N, R, P = 2**14, 8, 5       # 16 MiB per guess: one of the OWASP settings


def sha(data):
    return hashlib.sha256(data).hexdigest()


with open("plain.txt", "w") as plain, open("salted.txt", "w") as salted, open("scrypt.txt", "w") as slow:
    for user, pw in USERS:
        pw = pw.encode()
        print(user, sha(pw), file=plain)
        salt = os.urandom(16)
        print(user, salt.hex(), sha(salt + pw), file=salted)
        print(user, salt.hex(), hashlib.scrypt(pw, salt=salt, n=N, r=R, p=P, dklen=32).hex(), file=slow)
```

```sh
python3 leak.py
cat plain.txt
```

```output
alice 323725e8eff4df0a4974d6ea8c73017aa6467d94e09382745b7a988cec0fba0a
bob fdcecee1f5ed6f045f1e5875c11aa4c62cd2fb0a803f9767c3ee587b78da1d02
carol 323725e8eff4df0a4974d6ea8c73017aa6467d94e09382745b7a988cec0fba0a
dave 5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8
erin 6ea6869532c0a1e9d01448f8ad408b28b47a69f467729af821d96b96743b4e0f
frank 9de20c4f2a45aa77a25a831ca6711a06cec3f2365b4d7346d05e32f39b0bc3d0
```

---

## crack.py: the attack

One program, three modes. Unsalted: one hash per guess tests all users. Salted: one run per user. scrypt: the same loop, stopped after about 20 seconds.

```python crack.py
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
```

---

## Attack on unsalted SHA-256

Five of six passwords, in under a second, in Python on one core. Only the random password survives.

```sh
python3 crack.py plain
```

```output
alice  Summer2024!
bob    dr4g0n77
carol  Summer2024!
dave   password
erin   Phoenix1987
frank  (not found)
376188 guesses hashed in 0.69 s: 546,212 per second
```

---

## Attack on salted SHA-256

- `alice` and `carol` now have different digests, and tables made in advance are useless.
- But each guess is as cheap as before: the same five passwords fall.

```sh
cat salted.txt
python3 crack.py salted
```

```output
alice 3a0a8a2f97833d7e93c5bdaaaacc6ff5 4b8df5a2c6b3c891f4453d156e08a90c3a54913a0cf39cbad93e96231655ae66
bob 95c67f4d2a691c50b99173670c056e38 297e4928c5cc991d97df7239b46acbf394178ee6816adca2f2718b6ad596bb11
carol dd03d1f750731bc906de48dd6ba7cc64 30a10e2aa2a76040e30c509929279a74238bab9e270ca9dfac352c8a1a8139ab
dave 2728f36b1f197dbf68674245915d82ef a209cc20b451e9203bb2f6a6e36bf768804b8207696faf4f6df68447aab7a857
erin 202d0fc57c473649ef4c7415b4d7e2f4 05bf0c2154079f768c7594d156f36148766ac8467979c952cc6fe43f47abc8f4
frank 3403032560bf78c9abf032f47a1cb750 eea464fb380b362f24c7cf35259d7b34c9c112366e674c4bc7d388f123be613c
```

```output
alice  Summer2024!
bob    dr4g0n77
carol  Summer2024!
dave   password
erin   Phoenix1987
frank  (not found)
1513336 guesses hashed in 2.93 s: 516,994 per second
```

---

## How fast is SHA-256?

32831.42k means about 32.8 million bytes per second in 16-byte blocks: roughly 2 million hashes per second on one core of a small VPS. GPUs reach billions.

```sh
openssl speed -seconds 1 -bytes 16 sha256 2>/dev/null | tail -1
```

```output
sha256           32831.42k
```

---

## PBKDF2 by hand

A chain of HMACs, all combined with xor. It matches `hashlib.pbkdf2_hmac`.

```python pbkdf2.py
# pbkdf2.py: PBKDF2-HMAC-SHA256 by hand, for one output block (crypto09, RFC 8018).
import hashlib
import hmac


def pbkdf2_block(password, salt, rounds):
    u = hmac.digest(password, salt + (1).to_bytes(4, "big"), "sha256")   # U1
    result = int.from_bytes(u, "big")
    for _ in range(rounds - 1):
        u = hmac.digest(password, u, "sha256")                           # U2, U3, ...
        result ^= int.from_bytes(u, "big")                               # all xored together
    return result.to_bytes(32, "big")


pw, salt = b"Summer2024!", b"sixteen byte slt"
for rounds in (1, 2, 1000):
    ours = pbkdf2_block(pw, salt, rounds)
    theirs = hashlib.pbkdf2_hmac("sha256", pw, salt, rounds)
    print(f"rounds {rounds:>4}: {ours.hex()[:32]}...  same as hashlib: {ours == theirs}")
```

```sh
python3 pbkdf2.py
```

```output
rounds    1: c1fc0a05d993a46d3e31d4d15e5f4284...  same as hashlib: True
rounds    2: 80e704c6f79010a62f9073fb7086c9de...  same as hashlib: True
rounds 1000: c77e1faee3ca2a0dc23fd017ac0d7ea4...  same as hashlib: True
```

---

## What one guess costs

- Measured on a small, noisy VPS.
- PBKDF2 costs time only. scrypt also needs memory, about `128 * N * r` bytes.
- `N=2^14 r=8 p=5` is one of the settings OWASP lists.

```python cost.py
# cost.py: what one guess costs, in time and memory (crypto09).
import hashlib
import time

PW, SALT = b"Summer2024!", b"sixteen byte slt"


def bench(name, mem, f, budget=1.5):
    f()
    n, t = 0, time.perf_counter()
    while (dt := time.perf_counter() - t) < budget:
        f()
        n += 1
    ms = dt / n * 1000
    print(f"{name:<34} {mem:>8}   {ms:>10.4f} ms per guess")


def scrypt(log_n, p):
    n = 2**log_n
    return lambda: hashlib.scrypt(PW, salt=SALT, n=n, r=8, p=p, maxmem=256 * n * 8, dklen=32)


bench("sha256", "-", lambda: hashlib.sha256(SALT + PW).digest())
for rounds in (1_000, 100_000, 600_000):
    bench(f"pbkdf2-hmac-sha256, {rounds} rounds", "-", lambda: hashlib.pbkdf2_hmac("sha256", PW, SALT, rounds))
for log_n, p in ((12, 1), (13, 1), (14, 1), (15, 1), (14, 5)):
    bench(f"scrypt N=2^{log_n} r=8 p={p}", f"{128 * 2**log_n * 8 >> 20} MiB", scrypt(log_n, p))
```

```sh
python3 cost.py
```

```output
sha256                                    -       0.0013 ms per guess
pbkdf2-hmac-sha256, 1000 rounds           -       0.9120 ms per guess
pbkdf2-hmac-sha256, 100000 rounds         -      75.7923 ms per guess
pbkdf2-hmac-sha256, 600000 rounds         -     445.2579 ms per guess
scrypt N=2^12 r=8 p=1                 4 MiB      15.5749 ms per guess
scrypt N=2^13 r=8 p=1                 8 MiB      45.7525 ms per guess
scrypt N=2^14 r=8 p=1                16 MiB      96.8581 ms per guess
scrypt N=2^15 r=8 p=1                32 MiB     141.6263 ms per guess
scrypt N=2^14 r=8 p=5                16 MiB     381.6938 ms per guess
```

---

## Check scrypt against the RFC

The test vector from RFC 7914, section 12, starts with `fdbabe1c`. OpenSSL and Python give the same bytes.

```sh
openssl kdf -keylen 32 -kdfopt pass:password -kdfopt salt:NaCl -kdfopt n:1024 -kdfopt r:8 -kdfopt p:16 SCRYPT
python3 -c 'import hashlib; print(hashlib.scrypt(b"password", salt=b"NaCl", n=1024, r=8, p=16, dklen=32).hex())'
```

```output
FD:BA:BE:1C:9D:34:72:00:78:56:E7:19:0D:01:E9:FE:7C:6A:D7:CB:C8:23:78:30:E7:73:76:63:4B:37:31:62
```

```output
fdbabe1c9d3472007856e7190d01e9fe7c6ad7cbc8237830e77376634b373162
```

---

## Attack on scrypt

- About 3 guesses per second instead of 500 thousand: the whole list would take about 41 hours per user.
- `dave` still falls: his password is the first guess.

```sh
python3 crack.py scrypt
```

```output
alice  (not found)
bob    (not found)
carol  (not found)
dave   password
erin   (not found)
frank  (not found)
47 guesses hashed in 18.47 s: 3 per second
the full list of 376188 guesses would take 41.1 hours per user
```

---

## store.py: records and logins

- The record holds the algorithm, the parameters, the salt and the hash.
- `hmac.compare_digest` compares in constant time, and an unknown user costs the same work as a real one.
- `bob` has an old, cheap record. It is upgraded at his next successful login.

```python store.py
# store.py: storing and checking passwords, with parameters in the record (crypto09).
import base64
import hashlib
import hmac
import os
import time

CURRENT = (14, 8, 5)                                   # log2(N), r, p


def b64(b):
    return base64.b64encode(b).decode().rstrip("=")


def unb64(s):
    return base64.b64decode(s + "=" * (-len(s) % 4))


def derive(password, salt, params):
    ln, r, p = params
    return hashlib.scrypt(password.encode(), salt=salt, n=2**ln, r=r, p=p,
                          maxmem=256 * 2**ln * r, dklen=32)


def make_record(password, params=CURRENT):
    salt = os.urandom(16)                              # new and random for every record
    ln, r, p = params
    return f"$scrypt$ln={ln},r={r},p={p}${b64(salt)}${b64(derive(password, salt, params))}"


def check(password, record):
    _, _, ps, salt, digest = record.split("$")
    params = tuple(int(x.split("=")[1]) for x in ps.split(","))
    good = hmac.compare_digest(derive(password, unb64(salt), params), unb64(digest))
    return good, params


DUMMY = make_record("nobody has this password")


def login(db, user, password):
    record = db.get(user)
    good, params = check(password, record or DUMMY)    # unknown user: same work
    if record is None or not good:
        return "wrong user name or password"
    if params != CURRENT:                              # the one moment we know the password
        db[user] = make_record(password)
        return "welcome (record upgraded)"
    return "welcome"


db = {"alice": make_record("Summer2024!"), "carol": make_record("Summer2024!"),
      "bob": make_record("dr4g0n77", (12, 8, 1))}      # an old, cheaper record
for user, record in db.items():
    print(f"{user:<6} {record}")
for user, pw in (("alice", "Summer2024!"), ("alice", "summer2024!"), ("mallory", "x"),
                 ("bob", "dr4g0n77"), ("bob", "dr4g0n77")):
    t = time.perf_counter()
    answer = login(db, user, pw)
    print(f"login {user:<8} {answer:<28} {(time.perf_counter() - t) * 1000:5.0f} ms")
print("bob    " + db["bob"])
```

```sh
python3 store.py
```

```output
alice  $scrypt$ln=14,r=8,p=5$HCqV1Xp5ItolNiZqER2fsA$soEyFje/dajEyGI5wiUwvTwKgmdk6ETzASCP34joPgs
carol  $scrypt$ln=14,r=8,p=5$xqrnhSpTQRL4lLR+Bn+4+w$r94Gh2032SfqtZFd4h+EVrcjBy4xaTx9Cxs6G3lMEs0
bob    $scrypt$ln=12,r=8,p=1$QyKt+pubFvqtn5ikFZU9wg$n64JL7y70SxcmYLYZQpXlBGqCY/mk744SahycCyG8ek
login alice    welcome                        408 ms
login alice    wrong user name or password    417 ms
login mallory  wrong user name or password    379 ms
login bob      welcome (record upgraded)      432 ms
login bob      welcome                        416 ms
bob    $scrypt$ln=14,r=8,p=5$/R432AvLmuhlimhG5vNZiQ$MpWfHduyqX95HFVR1v7EiwvgCQBrgZWR6P+cDTpMDEQ
```

---

## The same idea in /etc/shadow

`$6$` is a scheme built on SHA-512, then the salt, then the hash. Ubuntu 24.04 uses yescrypt (`$y$`) by default.

```sh
openssl passwd -6 -salt Zk3nQ8sVt1 Summer2024!
```

```output
$6$Zk3nQ8sVt1$yRxc05ON7ad3WTeJ/C9RFOcoYAQ0cMwRNUuLlVkeh3wpit3v91zG1X4AGdFlfcd6FKvx0ymInZUOos8nX0I4Y/
```

---

## Cheat sheet

- Never store passwords, and never a plain or salted fast hash (MD5, SHA-1, SHA-256).
- New code: **Argon2id** from a good library. OWASP minimum: 19 MiB, 2 passes, 1 lane.
- No Argon2? scrypt with `N=2^17 r=8 p=1`, or an equivalent setting.
- Only FIPS functions allowed? PBKDF2-HMAC-SHA256 with 600000 rounds.
- Salt: 16 random bytes per record, stored in clear.
- Store the parameters with the hash, and upgrade old records at login.
- Compare in constant time, and do the same work for unknown users.
- Limit the login rate, and check new passwords against a list of known bad ones.

Next: **crypto10_secure_boot**, crypto and security
