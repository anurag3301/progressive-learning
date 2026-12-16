# dlog.py: brute-force discrete logarithms (find x with g^x = A mod p)
# for primes of growing size. Every 4 more bits means about 16x more work.
import random
import time

from primes import is_prime

rng = random.Random(6)
for bits in (16, 20, 24):
    p = (1 << bits) - 1
    while not is_prime(p):
        p -= 2
    g = 3
    x = rng.randrange(p // 2, p - 1)           # the secret
    A = pow(g, x, p)                           # what an eavesdropper sees
    t0 = time.perf_counter()
    y, cur = 0, 1
    while cur != A:                            # try g^0, g^1, g^2, ...
        cur = cur * g % p
        y += 1
    ms = (time.perf_counter() - t0) * 1000
    print(f"{bits}-bit p = {p:>8}: found x = {y:>8} after {y:>8} steps, {ms:8.1f} ms"
          f"  (check: g^x == A: {pow(g, y, p) == A})")
print("2048-bit p: about 2^2048 steps this way; the best known attack (the number")
print("field sieve) is far faster; NIST rates 2048 bits at about 112-bit security")
