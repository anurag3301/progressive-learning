# factor.py: break toy RSA moduli by trial division. Knowing p and q gives d.
import random
import time

from primes import is_prime


def prime(bits, rng):
    while True:
        x = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(x):
            return x


rng = random.Random(6)
for bits in (32, 40, 48):
    p, q = prime(bits // 2, rng), prime(bits // 2, rng)
    n = p * q
    t0 = time.perf_counter()
    f = 3
    while n % f:
        f += 2
    ms = (time.perf_counter() - t0) * 1000
    d = pow(65537, -1, (f - 1) * (n // f - 1))
    print(f"{bits}-bit n = {n:>15}: factor {f:>8} found in {ms:8.1f} ms -> d = {d}")
