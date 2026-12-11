<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```python file.py  source file (the word after the language is the file name)
  ```sh              commands to type
  ```output          what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with **OpenSSL 3**, **Python 3** and the Python **cryptography** package (on Ubuntu: `sudo apt install python3-cryptography`, or `pip install cryptography`). These outputs are from OpenSSL 3.0.13 and cryptography 41.0.7 on Ubuntu 24.04.

```sh
openssl version
python3 -c 'import cryptography; print("cryptography", cryptography.__version__)'
```

```output
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
cryptography 41.0.7
```

Every demo imports this shared file. Its keys and nonces are **public** demo values: real keys come from a CSPRNG or a key exchange.

```python common.py
"""Shared values for the crypto04 demos. These keys and nonces are PUBLIC demo values:
real code takes keys from a CSPRNG or a key exchange, never from source code."""
KEY16 = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")          # SP 800-38A test key (as in crypto03)
KEY32 = bytes(range(0x80, 0xA0))                                     # 80 81 ... 9f
MACKEY = bytes(range(0x40, 0x60))                                    # a separate key for the MAC
NONCE12 = bytes.fromhex("000000000000004a00000000")                  # 96-bit nonce
ORDER = b"pay 100 EUR to alice\n"                                    # the order from crypto03
SECRET = b"meet at gate 9, bring the key\n"                         # the secret from crypto03
HEADER = b"to: bank, ref 7"                                          # sent in clear, authenticated


def flip(data: bytes, off: int, mask: int) -> bytes:
    d = bytearray(data)
    d[off] ^= mask
    return bytes(d)


def show(label, b: bytes, n=None):
    h = b.hex() if n is None or len(b) <= n else b[:n].hex() + "..."
    print(f"{label:<9}{h}")
```

---

## HMAC from its definition (RFC 2104)

Pad the key to 64 bytes, hash `(key ^ ipad) || msg`, then hash `(key ^ opad) || inner`. Checked against RFC 4231 test case 2.

```python hmac_check.py
"""crypto04 demo 1: HMAC-SHA256 from its definition (RFC 2104), checked against
RFC 4231 test case 2 and Python's hmac module; then a changed order fails to verify."""
import hashlib
import hmac

from common import MACKEY, ORDER

B = 64                                            # SHA-256 block size in bytes


def my_hmac(key: bytes, msg: bytes) -> bytes:
    if len(key) > B:
        key = hashlib.sha256(key).digest()
    key = key.ljust(B, b"\x00")
    ipad = bytes(k ^ 0x36 for k in key)
    opad = bytes(k ^ 0x5C for k in key)
    inner = hashlib.sha256(ipad + msg).digest()
    return hashlib.sha256(opad + inner).digest()


key, msg = b"Jefe", b"what do ya want for nothing?"      # RFC 4231, test case 2
print("mine    ", my_hmac(key, msg).hex())
print("hmac    ", hmac.new(key, msg, hashlib.sha256).hexdigest())

tag = my_hmac(MACKEY, ORDER)
print("order   ", ORDER.decode().strip(), "  tag", tag.hex()[:24] + "...")
forged = ORDER.replace(b"100", b"900")
ok = hmac.compare_digest(my_hmac(MACKEY, forged), tag)   # constant-time compare
print("forged  ", forged.decode().strip(), "  verify:", "OK" if ok else "REJECTED")
```

---

## Run it, and ask OpenSSL

```sh
python3 hmac_check.py
printf 'what do ya want for nothing?' | openssl dgst -sha256 -hmac Jefe
```

```output
mine     5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843
hmac     5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843
order    pay 100 EUR to alice   tag e96ea09354c88f631681162d...
forged   pay 900 EUR to alice   verify: REJECTED
SHA2-256(stdin)= 5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843
```

- our dozen lines, Python's `hmac` and `openssl dgst` all give `5bdcc146...`, the RFC 4231 value
- changing 100 to 900 without the key: the tag no longer matches, **REJECTED**
- tags are compared with `hmac.compare_digest` (constant time), never with `==`

---

## Encrypt-then-MAC by hand

AES-128-CTR for secrecy, HMAC-SHA256 over nonce + ciphertext, two independent keys. `open_` checks the tag first and decrypts only if it matches.

```python etm.py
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
```

```sh
python3 etm.py
```

```output
sealed    21 bytes -> 53 bytes (ciphertext + 32-byte tag)
opened    pay 100 EUR to alice
forged    bad tag: message rejected, nothing decrypted
```

- 21 bytes of order + a 32-byte HMAC tag = 53 bytes
- the crypto03 bit flip (byte 4 XOR `08`) is caught by the tag; **nothing is decrypted**

---

## Poly1305 from scratch (RFC 8439)

Clamp `r`, append a `01` byte to each 16-byte block, accumulate `(acc + block) * r mod 2^130 - 5`, add `s`.

```python poly1305.py
"""crypto04 demo 3: Poly1305 from RFC 8439 section 2.5, checked against the test
vector in section 2.5.2 and against OpenSSL (via the cryptography package).
Teaching code: Python big integers, not constant time."""
from cryptography.hazmat.primitives.poly1305 import Poly1305

P = (1 << 130) - 5                                 # the prime that names it


def poly1305(key: bytes, msg: bytes) -> bytes:
    r = int.from_bytes(key[:16], "little")
    r &= 0x0ffffffc0ffffffc0ffffffc0fffffff         # "clamp" r
    s = int.from_bytes(key[16:], "little")
    acc = 0
    for i in range(0, len(msg), 16):
        block = msg[i:i + 16] + b"\x01"             # append a 1 byte to each block
        n = int.from_bytes(block, "little")
        acc = (acc + n) * r % P                    # evaluate the polynomial at r
    return ((acc + s) % (1 << 128)).to_bytes(16, "little")


key = bytes.fromhex("85d6be7857556d337f4452fe42d506a8"
                    "0103808afb0db2fd4abff6af4149f51b")
msg = b"Cryptographic Forum Research Group"
print("mine     ", poly1305(key, msg).hex())
print("openssl  ", Poly1305.generate_tag(key, msg).hex())
print("rfc 8439 ", "a8061dc1305136c6c22b8baf0c0127a9")
```

```sh
python3 poly1305.py
```

```output
mine      a8061dc1305136c6c22b8baf0c0127a9
openssl   a8061dc1305136c6c22b8baf0c0127a9
rfc 8439  a8061dc1305136c6c22b8baf0c0127a9
```

Our version, OpenSSL and the RFC 8439 section 2.5.2 value all agree.

---

## AEAD: one call, and tampering attempts

The RFC 8439 2.8.2 vector, then the order sealed with the header as **associated data** (authenticated, not encrypted), with ChaCha20-Poly1305 and AES-256-GCM.

```python aead.py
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
```

---

## Every tampered message is rejected

```sh
python3 aead.py
```

```output
== RFC 8439 2.8.2: 114 bytes in, 130 bytes out
ct       d31a8d34648e60db7b86afbc53ef7ec2...
tag      1ae10b594f09e26a7e902ecbd0600691
rfc tag  1ae10b594f09e26a7e902ecbd0600691
== ChaCha20-Poly1305  order: 21 bytes, sealed: 37 bytes
genuine                pay 100 EUR to alice
ciphertext 1 -> 9      InvalidTag: rejected
header ref 7 -> 8      InvalidTag: rejected
tag bit flipped        InvalidTag: rejected
other nonce            InvalidTag: rejected
== AES-256-GCM  order: 21 bytes, sealed: 37 bytes
genuine                pay 100 EUR to alice
ciphertext 1 -> 9      InvalidTag: rejected
header ref 7 -> 8      InvalidTag: rejected
tag bit flipped        InvalidTag: rejected
other nonce            InvalidTag: rejected
```

- the RFC vector matches: 114 bytes in, 130 out (+16-byte tag), tag `1ae10b59...`
- 21 bytes of order seal to 37: same-length ciphertext + a 16-byte tag
- a flipped ciphertext bit, a changed header (never encrypted), a flipped tag bit, a different nonce: all **InvalidTag**
- decrypt returns the authentic plaintext or raises; nothing in between

---

## GCM taken apart (NIST SP 800-38D)

Rebuild an AES-GCM ciphertext and tag from raw AES: CTR from counter 2, plus GHASH keyed by `H = AES_K(0)`. Then reuse a nonce.

```python gcm_parts.py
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
```

---

## GCM = CTR + GHASH, and nonce reuse

```sh
python3 gcm_parts.py
```

```output
== AES-128-GCM from the library
ct       b674bd1e7c8380d8748464f5637b7aa313fcfd9b5a
tag      d699b0867f974b72c2268c85976db285
== rebuilt from raw AES: CTR from counter 2, tag = GHASH_H(A, C) xor AES_K(J0)
ct       b674bd1e7c8380d8748464f5637b7aa313fcfd9b5a
tag      d699b0867f974b72c2268c85976db285
same?    True
== nonce reuse: two messages, same key, same nonce
c1 ^ c2 ^ order = meet at gate 9, bring
```

- our CTR + GHASH rebuild gives the library's ciphertext (`b674...`) and tag (`d699...`): all 37 bytes match
- GCM is encrypt-then-MAC: the tag covers the header and the **ciphertext**
- same key + same nonce = same keystream: knowing the order reveals the secret, as with CTR in crypto03
- a repeated GCM nonce also lets an attacker recover `H` and forge tags

Clean up: `rm -rf __pycache__`

---

## Speed: AEADs with and without hardware help

```sh
grep -o -m1 -w -E 'aes|pclmulqdq' /proc/cpuinfo | sort -u | tr '\n' ' '; echo
for a in aes-128-gcm aes-256-gcm chacha20-poly1305; do
  openssl speed -elapsed -seconds 2 -bytes 16384 -evp $a 2>/dev/null | tail -1
done
OPENSSL_ia32cap="~0x200000200000000" openssl speed -elapsed -seconds 2 -bytes 16384 -evp aes-128-gcm 2>/dev/null | tail -1
```

```output
aes pclmulqdq 
AES-128-GCM    3418406.91k
AES-256-GCM    2327314.43k
ChaCha20-Poly1305  1293524.99k
AES-128-GCM     185647.10k
```

- thousands of bytes per second on 16 KiB buffers (from the recorded run on a small VPS; yours will differ)
- AES-128-GCM about 3.4 GB/s, AES-256-GCM 2.3, ChaCha20-Poly1305 1.3
- with AES-NI and PCLMULQDQ masked off, AES-128-GCM drops to about 0.19 GB/s, roughly 18x slower
- that is why ChaCha20-Poly1305 exists: fast and constant time in plain software

---

## Cheat sheet

- a **MAC** turns a key and a message into a tag nobody without the key can forge; **HMAC** builds one from a hash
- compare tags in **constant time** (`hmac.compare_digest`, `CRYPTO_memcmp`, `sodium_memcmp`)
- combine encryption and a MAC as **encrypt-then-MAC**, with separate keys, and the nonce under the MAC
- **verify, then decrypt**: a forged message must never reach the decryptor
- **AEAD**: key + nonce + plaintext + associated data in, ciphertext + 16-byte tag out; decrypt returns plaintext or fails
- **AES-GCM** = CTR + GHASH; **ChaCha20-Poly1305** = stream cipher + one-time polynomial MAC
- never reuse a nonce under one key: it leaks plaintext and enables forgeries
- use a library AEAD (libsodium, OpenSSL EVP, Python cryptography), not your own construction

Next: **crypto05**, randomness.
