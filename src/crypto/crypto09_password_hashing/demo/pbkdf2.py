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
