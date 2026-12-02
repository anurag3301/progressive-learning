"""birthday.py: generic attacks on SHA-256 cut down to n bits (hand-written for
crypto02). A preimage takes about 2^n tries, a collision only about 2^(n/2):
the birthday bound. Full SHA-256 has n = 256."""
import hashlib
import sys
import time


def h(i, n):
    d = hashlib.sha256(i.to_bytes(8, "big")).digest()
    return int.from_bytes(d, "big") >> (256 - n)


def preimage(target, n):
    i = 0
    while True:
        i += 1
        if h(i, n) == target:
            return i


def collision(n, start):
    seen = {}
    i = start
    while True:
        i += 1
        v = h(i, n)
        if v in seen:
            return i - start, seen[v], i
        seen[v] = i


n_list = [int(a) for a in sys.argv[1:]] or [16, 20, 24]
print(f"{'bits':>4} {'preimage tries':>15} {'2^n':>10} {'collision tries':>16} {'2^(n/2)':>9}")
for n in n_list:
    target = h(0, n)                # find another input with the same n-bit hash as input 0
    t0 = time.perf_counter()
    p = preimage(target, n)
    tp = time.perf_counter() - t0
    c, a, b = collision(n, 10**9)
    print(f"{n:>4} {p:>15,} {2**n:>10,} {c:>16,} {2**(n // 2):>9,}   (preimage {tp:.1f} s)")
