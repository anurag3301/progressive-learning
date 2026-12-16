# x25519_scratch.py: X25519 from the pseudo-code in RFC 7748 section 5, checked
# against the RFC's test vector (section 6.1) and against OpenSSL.
# Teaching code: Python integers are not constant time. Never use this for real keys.
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

P = 2**255 - 19
A24 = 121665


def clamp(k: bytes) -> int:
    k = bytearray(k)
    k[0] &= 248                  # multiple of 8 (the cofactor)
    k[31] &= 127                 # below 2^255
    k[31] |= 64                  # top bit set: fixed ladder length
    return int.from_bytes(k, "little")


def x25519(k: bytes, u: bytes) -> bytes:
    k, x1 = clamp(k), int.from_bytes(u, "little") & ((1 << 255) - 1)
    x2, z2, x3, z3, swap = 1, 0, x1, 1, 0
    for t in reversed(range(255)):       # Montgomery ladder, one step per bit
        kt = (k >> t) & 1
        swap ^= kt
        if swap:
            x2, x3, z2, z3 = x3, x2, z3, z2
        swap = kt
        A, B = x2 + z2, x2 - z2
        AA, BB = A * A % P, B * B % P
        E = AA - BB
        C, D = x3 + z3, x3 - z3
        DA, CB = D * A % P, C * B % P
        x3, z3 = (DA + CB) ** 2 % P, x1 * (DA - CB) ** 2 % P
        x2, z2 = AA * BB % P, E * (AA + A24 * E) % P
    if swap:
        x2, z2 = x3, z3
    return (x2 * pow(z2, P - 2, P) % P).to_bytes(32, "little")


BASE = bytes([9]) + bytes(31)            # u = 9
a = bytes.fromhex("77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a")
b = bytes.fromhex("5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb")
K = "4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742"
A, B = x25519(a, BASE), x25519(b, BASE)
print("RFC 7748 6.1 Alice public:", A.hex())
print("RFC 7748 6.1 Bob public:  ", B.hex())
print("shared, Alice side:       ", x25519(a, B).hex())
print("shared, Bob side:         ", x25519(b, A).hex())
print("matches the RFC's K:", x25519(a, B).hex() == K)

ok = 0
for _ in range(100):                     # random keys: our ladder vs OpenSSL's
    sk = X25519PrivateKey.generate()
    raw = sk.private_bytes_raw()
    pub = sk.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    ok += x25519(raw, BASE) == pub
print(f"random keys where scratch == OpenSSL: {ok}/100")
