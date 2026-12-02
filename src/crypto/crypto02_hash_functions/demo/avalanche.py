"""avalanche.py: flip one input bit, count how many of the 256 output bits change
(hand-written for crypto02). A good hash changes about half of them, and which
half looks random."""
import hashlib
import random
import sys


def bits(b):
    return int.from_bytes(b, "big")


def diff(a, b):
    return bin(bits(a) ^ bits(b)).count("1")


m1 = sys.argv[1].encode()
m2 = bytearray(m1)
m2[-1] ^= 0x01                      # flip the lowest bit of the last byte
m2 = bytes(m2)
h1, h2 = hashlib.sha256(m1).digest(), hashlib.sha256(m2).digest()
print(f"{m1.decode()!r:24} {h1.hex()}")
print(f"{m2.decode()!r:24} {h2.hex()}")
print(f"input bits changed : 1 of {len(m1) * 8}")
print(f"output bits changed: {diff(h1, h2)} of 256")

# the same experiment 10,000 times: random 32-byte inputs, one random bit flipped
rng = random.Random(2)              # fixed seed: the numbers below are reproducible
counts = []
for _ in range(10_000):
    x = bytearray(rng.randbytes(32))
    y = bytearray(x)
    k = rng.randrange(256)
    y[k // 8] ^= 1 << (k % 8)
    counts.append(diff(hashlib.sha256(x).digest(), hashlib.sha256(bytes(y)).digest()))
mean = sum(counts) / len(counts)
print(f"10,000 random single-bit flips: mean {mean:.2f}, min {min(counts)}, max {max(counts)}")
