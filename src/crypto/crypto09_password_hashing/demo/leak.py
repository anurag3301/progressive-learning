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
