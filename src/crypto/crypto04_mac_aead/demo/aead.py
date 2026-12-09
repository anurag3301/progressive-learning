"""crypto04 demo 4: AEAD. ChaCha20-Poly1305 against the RFC 8439 section 2.8.2 test
vector, then our payment order sealed with a clear-text header as associated data,
and four tampering attempts. Same again with AES-256-GCM."""
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

from common import HEADER, KEY32, NONCE12, ORDER, flip, show

# RFC 8439, 2.8.2
pt = (b"Ladies and Gentlemen of the class of '99: If I could offer you only one tip "
      b"for the future, sunscreen would be it.")
aad = bytes.fromhex("50515253c0c1c2c3c4c5c6c7")
nonce = bytes.fromhex("070000004041424344454647")
out = ChaCha20Poly1305(KEY32).encrypt(nonce, pt, aad)
print("== RFC 8439 2.8.2:", len(pt), "bytes in,", len(out), "bytes out")
show("ct", out[:-16], 16)
show("tag", out[-16:])
print("rfc tag  1ae10b594f09e26a7e902ecbd0600691")


def attempt(name, aead, nonce, blob, ad):
    try:
        print(f"{name:<22}", aead.decrypt(nonce, blob, ad).decode().strip())
    except InvalidTag:
        print(f"{name:<22}", "InvalidTag: rejected")


for aead, label in ((ChaCha20Poly1305(KEY32), "ChaCha20-Poly1305"), (AESGCM(KEY32), "AES-256-GCM")):
    blob = aead.encrypt(NONCE12, ORDER, HEADER)
    print("==", label, " order:", len(ORDER), "bytes, sealed:", len(blob), "bytes")
    attempt("genuine", aead, NONCE12, blob, HEADER)
    attempt("ciphertext 1 -> 9", aead, NONCE12, flip(blob, 4, 0x08), HEADER)
    attempt("header ref 7 -> 8", aead, NONCE12, blob, HEADER.replace(b"7", b"8"))
    attempt("tag bit flipped", aead, NONCE12, flip(blob, len(blob) - 1, 0x01), HEADER)
    attempt("other nonce", aead, flip(NONCE12, 11, 0x01), blob, HEADER)
