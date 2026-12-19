# rsa_real.py: look inside a real RSA-2048 key made by OpenSSL, then use it properly (OAEP).
import math
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import load_pem_private_key

with open(sys.argv[1], "rb") as f:
    key = load_pem_private_key(f.read(), password=None)
pn = key.private_numbers()
n, e = pn.public_numbers.n, pn.public_numbers.e
print(f"n: {n.bit_length()} bits, e = {e}")
print(f"p: {pn.p.bit_length()} bits, q: {pn.q.bit_length()} bits, p*q == n: {pn.p * pn.q == n}")
lam = math.lcm(pn.p - 1, pn.q - 1)
print(f"e*d mod lcm(p-1, q-1) = {e * pn.d % lam}")

oaep = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
pub = key.public_key()
c1 = pub.encrypt(b"yes", oaep)
c2 = pub.encrypt(b"yes", oaep)
print(f"OAEP ciphertext: {len(c1)} bytes; same message twice gives same bytes: {c1 == c2}")
print("decrypts to:", key.decrypt(c1, oaep))
