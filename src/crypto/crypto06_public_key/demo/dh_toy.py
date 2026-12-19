# dh_toy.py: Diffie-Hellman with tiny numbers, then with a real 2048-bit group
# (ffdhe2048 from RFC 7919, exported by OpenSSL into ffdhe2048.pem by run.sh).
import secrets
import sys

from cryptography.hazmat.primitives.serialization import load_pem_parameters

print("--- toy group: p = 23, g = 5")
p, g = 23, 5
a, b = 6, 15                      # Alice's and Bob's secret exponents
A = pow(g, a, p)                  # Alice sends A = g^a mod p
B = pow(g, b, p)                  # Bob sends   B = g^b mod p
print(f"Alice: secret a = {a:2}, sends A = {g}^{a} mod {p} = {A}")
print(f"Bob:   secret b = {b:2}, sends B = {g}^{b} mod {p} = {B}")
print(f"Alice computes B^a mod p = {pow(B, a, p)}")
print(f"Bob   computes A^b mod p = {pow(A, b, p)}")
print("powers of 5 mod 23:", [pow(g, x, p) for x in range(1, 23)])

print("--- real group: ffdhe2048 (RFC 7919)")
with open(sys.argv[1], "rb") as f:
    nums = load_pem_parameters(f.read()).parameter_numbers()
p, g = nums.p, nums.g
print(f"p has {p.bit_length()} bits, g = {g}")
print(f"p = {hex(p)[:34]}...{hex(p)[-16:]}")
a = secrets.randbelow(p - 3) + 2
b = secrets.randbelow(p - 3) + 2
A, B = pow(g, a, p), pow(g, b, p)
k1, k2 = pow(B, a, p), pow(A, b, p)
print(f"A = {hex(A)[:26]}...  ({A.bit_length()} bits)")
print(f"B = {hex(B)[:26]}...  ({B.bit_length()} bits)")
print("shared secrets equal:", k1 == k2, f"({k1.bit_length()} bits)")
