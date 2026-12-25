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
