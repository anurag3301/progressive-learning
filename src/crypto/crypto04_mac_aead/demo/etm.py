"""crypto04 demo 2: encrypt-then-MAC by hand. AES-128-CTR for secrecy, HMAC-SHA256
over nonce + ciphertext for integrity, two independent keys. The receiver checks the
tag first and never decrypts a forged message."""
import hashlib
import hmac

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from common import KEY16, MACKEY, ORDER, flip

CTR0 = bytes.fromhex("f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff")    # counter block (crypto03)


def seal(pt: bytes) -> bytes:
    enc = Cipher(algorithms.AES(KEY16), modes.CTR(CTR0)).encryptor()
    ct = enc.update(pt) + enc.finalize()
    tag = hmac.new(MACKEY, CTR0 + ct, hashlib.sha256).digest()
    return ct + tag


def open_(blob: bytes) -> bytes:
    ct, tag = blob[:-32], blob[-32:]
    want = hmac.new(MACKEY, CTR0 + ct, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, want):
        raise ValueError("bad tag: message rejected, nothing decrypted")
    dec = Cipher(algorithms.AES(KEY16), modes.CTR(CTR0)).decryptor()
    return dec.update(ct) + dec.finalize()


blob = seal(ORDER)
print("sealed   ", len(ORDER), "bytes ->", len(blob), "bytes (ciphertext + 32-byte tag)")
print("opened   ", open_(blob).decode().strip())
bad = flip(blob, 4, 0x08)                  # the crypto03 attack: 1 -> 9
try:
    print("opened   ", open_(bad).decode().strip())
except ValueError as e:
    print("forged   ", e)
