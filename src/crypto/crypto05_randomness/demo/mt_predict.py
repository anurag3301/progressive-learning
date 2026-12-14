# mt_predict.py: Python's random module is also MT19937; clone it the same way.
import random
import secrets


def untemper(y):
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    x = y
    for _ in range(4):
        x = y ^ ((x << 7) & 0x9D2C5680)
    x &= 0xFFFFFFFF
    x ^= x >> 11
    x ^= x >> 22
    return x


victim = random.Random(secrets.randbits(64))          # unknown seed
seen = [victim.getrandbits(32) for _ in range(624)]   # what the attacker observes

clone = random.Random()
clone.setstate((3, tuple(untemper(v) for v in seen) + (624,), None))

pred = [clone.getrandbits(32) for _ in range(5)]
real = [victim.getrandbits(32) for _ in range(5)]
print("predicted:", [f"{v:08x}" for v in pred])
print("actual:   ", [f"{v:08x}" for v in real])
print("next randint(1, 6) rolls, predicted:", [clone.randint(1, 6) for _ in range(10)])
print("next randint(1, 6) rolls, actual:   ", [victim.randint(1, 6) for _ in range(10)])
