"""crypto04 demo 5: GCM taken apart (NIST SP 800-38D). Rebuild an AES-GCM ciphertext
and tag from raw AES: CTR mode starting at counter 2, plus GHASH, a polynomial MAC in
GF(2^128) keyed by H = AES_K(0). Then nonce reuse. Teaching code, not constant time."""
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from common import HEADER, KEY16, NONCE12, ORDER, SECRET, show

R = 0xE1 << 120                                    # x^128 + x^7 + x^2 + x + 1, reflected


def aes(block: bytes) -> bytes:                    # one raw AES block (ECB on 16 bytes)
    e = Cipher(algorithms.AES(KEY16), modes.ECB()).encryptor()
    return e.update(block) + e.finalize()


def gmul(x: int, y: int) -> int:                   # SP 800-38D, algorithm 1
    z, v = 0, y
    for i in range(127, -1, -1):
        if (x >> i) & 1:
            z ^= v
        v = (v >> 1) ^ R if v & 1 else v >> 1
    return z


def ghash(h: int, aad: bytes, ct: bytes) -> int:
    def pad(b):
        return b + b"\x00" * (-len(b) % 16)
    data = pad(aad) + pad(ct) + (8 * len(aad)).to_bytes(8, "big") + (8 * len(ct)).to_bytes(8, "big")
    y = 0
    for i in range(0, len(data), 16):
        y = gmul(y ^ int.from_bytes(data[i:i + 16], "big"), h)
    return y


lib = AESGCM(KEY16).encrypt(NONCE12, ORDER, HEADER)
print("== AES-128-GCM from the library")
show("ct", lib[:-16])
show("tag", lib[-16:])

j0 = NONCE12 + b"\x00\x00\x00\x01"                 # 96-bit nonce || counter 1
ctr = Cipher(algorithms.AES(KEY16), modes.CTR(NONCE12 + b"\x00\x00\x00\x02")).encryptor()
ct = ctr.update(ORDER) + ctr.finalize()            # encryption is plain CTR from counter 2
h = int.from_bytes(aes(bytes(16)), "big")          # the GHASH key H = AES_K(0^128)
tag = (ghash(h, HEADER, ct) ^ int.from_bytes(aes(j0), "big")).to_bytes(16, "big")
print("== rebuilt from raw AES: CTR from counter 2, tag = GHASH_H(A, C) xor AES_K(J0)")
show("ct", ct)
show("tag", tag)
print("same?   ", ct + tag == lib)

print("== nonce reuse: two messages, same key, same nonce")
c1 = AESGCM(KEY16).encrypt(NONCE12, ORDER, b"")
c2 = AESGCM(KEY16).encrypt(NONCE12, SECRET, b"")
x = bytes(a ^ b ^ c for a, b, c in zip(c1, c2, ORDER))   # attacker knows ORDER
print("c1 ^ c2 ^ order =", x.decode("latin-1").replace("\n", "."))
