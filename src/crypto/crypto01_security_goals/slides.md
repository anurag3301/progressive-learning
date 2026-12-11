<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```python file.py  source file (the word after the language is the file name)
  ```sh              commands to type
  ```output          what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with **OpenSSL 3** and **Python 3** (these outputs are from OpenSSL 3.0.13 and Python 3.12.3 on Ubuntu 24.04), plus `xxd`, `od`, `cmp` and `sha256sum`.

```sh
openssl version
```

```output
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
```

Work in one folder. The passwords and keys on these slides are demo values only. The salt is random, so your hex dumps and HMAC values will differ from the ones shown. (The recorded run used `set -x`; its `+ command` trace lines are left out of the output blocks.)

---

## The payment order

One line of text. The payee starts at byte 4, the amount (eight digits) at byte 20.

```txt order.txt
TO: alice   AMOUNT: 00000100 EUR
```

```sh
cat order.txt
od -An -c order.txt | head -2
```

```output
TO: alice   AMOUNT: 00000100 EUR
   T   O   :       a   l   i   c   e               A   M   O   U
   N   T   :       0   0   0   0   0   1   0   0       E   U   R
```

The attacker never needs this file, only its **format**: that is known plaintext.

---

## Encrypt it with AES-256-CTR

```sh
openssl enc -aes-256-ctr -pbkdf2 -pass pass:correct-horse -in order.txt -out order.enc
wc -c order.txt order.enc
xxd order.enc
```

```output
33 order.txt
49 order.enc
82 total
00000000: 5361 6c74 6564 5f5f 8ade 0f11 384a bb37  Salted__....8J.7
00000010: c54f 17d8 4cc2 75b9 e5a1 a83d 0ad4 dfc3  .O..L.u....=....
00000020: 5dd3 d59e 9cbf b0f1 a3b3 537b 2385 f1a4  ].........S{#...
00000030: 74                                       t
```

- 49 = 33 bytes of ciphertext + a 16-byte header: `Salted__` and 8 random salt bytes
- CTR adds no padding, so plaintext byte *i* sits at file offset **16 + i**: payee at 20, amount at 36
- the rest looks like noise; a passive attacker learns only the length

---

## The attacker's tool

It XORs `KNOWN xor WANTED` into the file. It never sees a key and never decrypts.

```python flip.py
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
```

---

## Change the amount and the payee, without the key

```sh
cp order.enc order.orig.enc
python3 flip.py order.enc 36 00000100 99000100
python3 flip.py order.enc 20 alice mallo
cmp -l order.orig.enc order.enc | wc -l
openssl enc -d -aes-256-ctr -pbkdf2 -pass pass:correct-horse -in order.enc; echo "exit status $?"
```

```output
flipped 8 bytes at offset 36: '00000100' -> '99000100'
flipped 5 bytes at offset 20: 'alice' -> 'mallo'
7
TO: mallo   AMOUNT: 99000100 EUR
exit status 0
```

- only **7 bytes** changed: two digits and five letters
- the bank decrypts with the right password and gets a valid-looking order to `mallo` for 99,000,100 EUR
- exit status 0: decryption cannot notice. Encryption gave **confidentiality only**

---

## CBC is no better

Flip one byte in ciphertext block 1 (file offset 20) from `0` to `9`:

```sh
openssl enc -aes-256-cbc -pbkdf2 -pass pass:correct-horse -in order.txt -out cbc.enc
python3 flip.py cbc.enc 20 0 9
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:correct-horse -in cbc.enc | od -An -c; echo "exit status $?"
```

```output
flipped 1 bytes at offset 20: '0' -> '9'
 032 263 332 302   Z 223   V   $ 274 304   w 377   '   ,   m   M
   N   T   :       9   0   0   0   0   1   0   0       E   U   R
  \n
exit status 0
```

- plaintext block 1 (16 bytes) is garbage, but block 2 has the **same byte flipped**: the amount now starts with `9`
- still exit status 0; a parser that reads only the amount never notices

---

## A plain hash does not help

```sh
cp order.orig.enc order.enc
sha256sum order.enc > order.enc.sha256
python3 flip.py order.enc 36 00000100 99000100
sha256sum -c order.enc.sha256
sha256sum order.enc > order.enc.sha256
sha256sum -c order.enc.sha256
```

```output
flipped 8 bytes at offset 36: '00000100' -> '99000100'
order.enc: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
order.enc: OK
```

- the first check catches the flip
- but the attacker controls the storage: they just **recompute** the checksum, and the check says `OK`
- a hash has no key, so anyone can produce it; it detects accidents, not attackers

---

## A MAC needs a key: encrypt-then-MAC with HMAC

A separate 32-byte MAC key (not the encryption key), HMAC-SHA256 over the ciphertext:

```sh
MK=6d61632d6b65792d6e6f742d7468652d656e632d6b65792d6465616d6f2121
cp order.orig.enc order.enc
openssl dgst -sha256 -mac HMAC -macopt hexkey:$MK order.enc | tee order.enc.mac
python3 flip.py order.enc 36 00000100 99000100
openssl dgst -sha256 -mac HMAC -macopt hexkey:$MK order.enc
openssl dgst -sha256 -mac HMAC -macopt hexkey:$MK order.enc | cmp -s - order.enc.mac && echo "MAC ok" || echo "MAC MISMATCH: reject, do not decrypt"
```

```output
HMAC-SHA2-256(order.enc)= 807d80bd0d6762321a94cb3f2a89bc0fd9a9462182f097c06f04dc40607e0c60
flipped 8 bytes at offset 36: '00000100' -> '99000100'
HMAC-SHA2-256(order.enc)= 966af215e62caafa05d94054613015e72d49d7ba0b60d795748c7182eea71f48
MAC MISMATCH: reject, do not decrypt
```

- the tag over the tampered file (`966a...`) has nothing in common with the stored one (`807d...`)
- without `MK` the attacker cannot compute a matching tag
- check the tag **first**, decrypt only if it matches; real code compares tags in constant time (`CRYPTO_memcmp`, `sodium_memcmp`)

---

## openssl enc refuses authenticated modes

```sh
openssl enc -aes-256-gcm -pbkdf2 -pass pass:correct-horse -in order.txt -out gcm.enc; echo "exit status $?"
```

```output
enc: AEAD ciphers not supported
enc: Use -help for summary.
exit status 1
```

On purpose: `openssl enc` streams its output before a tag could be checked. For AES-GCM or ChaCha20-Poly1305 (AEAD), use a library; that is crypto04.

---

## A "secret algorithm" cipher

Repeating-key XOR with an 8-byte key. Its designer relied on nobody knowing how it works.

```python homebrew.py
"""homebrew.py: a "secret algorithm" cipher (hand-written for crypto01, do not use).

Repeating-key XOR with an 8-byte key. Its designer hoped nobody would learn
how it works. usage:
  python3 homebrew.py enc KEY IN OUT     encrypt (same as decrypt)
  python3 homebrew.py crack KNOWN_PLAIN CIPHER1 CIPHER2
      known-plaintext attack: recover the key from one (plain, cipher) pair,
      then decrypt a second ciphertext made with the same key."""
import sys


def xor(data, key):
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


if sys.argv[1] == "enc":
    key = sys.argv[2].encode()
    open(sys.argv[4], "wb").write(xor(open(sys.argv[3], "rb").read(), key))
else:
    plain = open(sys.argv[2], "rb").read()
    c1 = open(sys.argv[3], "rb").read()
    c2 = open(sys.argv[4], "rb").read()
    stream = xor(plain, c1)          # plain xor cipher = the key, repeated
    for n in range(1, 17):           # smallest period that explains the stream
        if all(stream[i] == stream[i % n] for i in range(len(stream))):
            break
    key = stream[:n]
    print(f"key length {n}, key = {key!r}")
    print("second message:", xor(c2, key).decode(), end="")
```

The second message it will protect:

```txt memo.txt
The payroll run moves to Friday. Keep this quiet.
```

---

## Kerckhoffs: one known plaintext breaks it

```sh
python3 homebrew.py enc K3yS3cr3 order.txt order.hb
python3 homebrew.py enc K3yS3cr3 memo.txt memo.hb
xxd memo.hb | head -2
python3 homebrew.py crack order.txt order.hb memo.hb
```

```output
00000000: 1f5b 1c73 4302 0b41 245f 1573 4116 1c13  .[.sC..A$_.sA...
00000010: 265c 0f36 4043 065c 6b75 0b3a 5702 0b1d  &\.6@C.\ku.:W...
key length 8, key = b'K3yS3cr3'
second message: The payroll run moves to Friday. Keep this quiet.
```

- the ciphertext looks as random as AES output did
- once the algorithm is known, the order format alone gives the key: `plain xor cipher` = key repeated, period 8
- with the key, every other message falls: the memo is read in full
- AES-CTR is XOR too; the difference is a keystream that never repeats

Clean up: `rm -f order.enc order.orig.enc cbc.enc order.enc.sha256 order.enc.mac gcm.enc order.hb memo.hb`

---

## Cheat sheet

- three goals: **confidentiality**, **integrity**, **authenticity**; availability is not something crypto can give
- design for an **active** attacker who knows plaintext formats and your algorithm
- **Kerckhoffs**: only the key is secret; a secret algorithm is no extra security
- encryption alone is **malleable**: CTR flips map 1:1 to plaintext, CBC flips garble one block and edit the next
- a **hash** is not a MAC: anyone can recompute it
- a **MAC** (HMAC) needs a key; use a separate key from the cipher, **encrypt-then-MAC**
- **verify before you decrypt**, and compare tags in constant time
- better: an **AEAD** mode (AES-GCM, ChaCha20-Poly1305) from a library
- never reuse a key or keystream

Next: **crypto02**, hash functions.
