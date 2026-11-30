"""flip.py: the attacker's tool (hand-written for crypto01). It never sees the key.

usage: python3 flip.py FILE OFFSET KNOWN WANTED
XORs (KNOWN xor WANTED) into FILE at OFFSET, in place. Against a stream cipher
(AES-CTR) this turns plaintext KNOWN into WANTED after decryption."""
import sys

path, off, known, wanted = sys.argv[1], int(sys.argv[2]), sys.argv[3].encode(), sys.argv[4].encode()
assert len(known) == len(wanted)
data = bytearray(open(path, "rb").read())
for i, (k, w) in enumerate(zip(known, wanted)):
    data[off + i] ^= k ^ w
open(path, "wb").write(data)
print(f"flipped {len(known)} bytes at offset {off}: {known.decode()!r} -> {wanted.decode()!r}")
