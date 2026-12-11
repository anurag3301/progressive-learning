<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```python file.py  source file (the word after the language is the file name)
  ```sh              commands to type
  ```output          what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with coreutils, **OpenSSL 3** and **Python 3** (standard library only).

```sh
sha256sum --version | head -1
openssl version
python3 --version
```

```output
sha256sum (GNU coreutils) 9.4
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
Python 3.12.3
```

Put every file from these slides in one folder. The secret in `length_ext.py` is a demo value. (The recorded run used `set -x`; its `+ command` trace lines are left out of the output blocks.)

---

## A digest: fixed size, any input

```txt order.txt
pay 100 EUR to alice
```

```sh
cat order.txt
sha256sum order.txt
printf 'pay 100 EUR to alice\n' | sha256sum
head -c 100000000 /dev/zero | sha256sum
printf '' | sha256sum
openssl dgst -sha256 order.txt
```

```output
pay 100 EUR to alice
02d442291398a9e337df70ada77491c894253bed6d7f13a8b8066f890df88cb1  order.txt
02d442291398a9e337df70ada77491c894253bed6d7f13a8b8066f890df88cb1  -
a993f8c574e0fea8c1cdcbcd9408d9e2e107ee6e4d120edcfa11decd53fa0cae  -
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  -
SHA2-256(order.txt)= 02d442291398a9e337df70ada77491c894253bed6d7f13a8b8066f890df88cb1
```

- same bytes, same digest: the hash sees bytes, not file names
- 100 MB of zeros and the empty input both give **64 hex characters** (256 bits)
- `e3b0c442...` is the digest of nothing; worth recognising in logs
- OpenSSL calls it SHA2-256 and agrees with coreutils
- no key: anyone can compute it

---

## The avalanche effect

Flip one input bit and count how many of the 256 output bits change; then repeat 10,000 times with a fixed seed.

```python avalanche.py
"""avalanche.py: flip one input bit, count how many of the 256 output bits change
(hand-written for crypto02). A good hash changes about half of them, and which
half looks random."""
import hashlib
import random
import sys


def bits(b):
    return int.from_bytes(b, "big")


def diff(a, b):
    return bin(bits(a) ^ bits(b)).count("1")


m1 = sys.argv[1].encode()
m2 = bytearray(m1)
m2[-1] ^= 0x01                      # flip the lowest bit of the last byte
m2 = bytes(m2)
h1, h2 = hashlib.sha256(m1).digest(), hashlib.sha256(m2).digest()
print(f"{m1.decode()!r:24} {h1.hex()}")
print(f"{m2.decode()!r:24} {h2.hex()}")
print(f"input bits changed : 1 of {len(m1) * 8}")
print(f"output bits changed: {diff(h1, h2)} of 256")

# the same experiment 10,000 times: random 32-byte inputs, one random bit flipped
rng = random.Random(2)              # fixed seed: the numbers below are reproducible
counts = []
for _ in range(10_000):
    x = bytearray(rng.randbytes(32))
    y = bytearray(x)
    k = rng.randrange(256)
    y[k // 8] ^= 1 << (k % 8)
    counts.append(diff(hashlib.sha256(x).digest(), hashlib.sha256(bytes(y)).digest()))
mean = sum(counts) / len(counts)
print(f"10,000 random single-bit flips: mean {mean:.2f}, min {min(counts)}, max {max(counts)}")
```

---

## One bit in, half the bits out

```sh
python3 avalanche.py 'pay 100 EUR to alice'
```

```output
'pay 100 EUR to alice'   744f935ce1d0f599db2b5476b9d805e715f8fa77045c2653ebfa7e69e17e0e94
'pay 100 EUR to alicd'   dc5c8d481b96261f8e51ba26e2b2e19004838576d9b07e49fc944999e45a93a4
input bits changed : 1 of 160
output bits changed: 127 of 256
10,000 random single-bit flips: mean 128.05, min 97, max 157
```

- `e` to `d` is a one-bit change; the two digests share nothing visible
- 127 of 256 bits flipped; over 10,000 trials the mean is **128.05**, exactly half
- so a digest says nothing about how similar two inputs were

---

## SHA-256 from scratch (FIPS 180-4)

Teaching code: pad, split into 64-byte blocks, chain the compression function from the IV. `h` and `prefix_len` let a caller resume from any state.

```python sha256.py
"""sha256.py: SHA-256 from FIPS 180-4, written for crypto02 (hand-written,
for teaching; use hashlib in real code). It exposes the Merkle-Damgard
structure: pad the message, split it into 64-byte blocks, and run the
compression function on each block, starting from the IV.

usage: python3 sha256.py TEXT        prints the padding, every chaining value
                                     and the digest, and checks it against hashlib
"""
import hashlib
import struct
import sys

# FIPS 180-4 section 4.2.2: first 32 bits of the fractional parts of the cube
# roots of the first 64 primes
K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]
# FIPS 180-4 section 5.3.3: fractional parts of the square roots of the first 8 primes
IV = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]

M32 = 0xFFFFFFFF


def rotr(x, n):
    return ((x >> n) | (x << (32 - n))) & M32


def compress(h, block):
    """One application of the compression function: 8 words + 64 bytes -> 8 words."""
    w = list(struct.unpack(">16I", block))
    for t in range(16, 64):
        s0 = rotr(w[t - 15], 7) ^ rotr(w[t - 15], 18) ^ (w[t - 15] >> 3)
        s1 = rotr(w[t - 2], 17) ^ rotr(w[t - 2], 19) ^ (w[t - 2] >> 10)
        w.append((w[t - 16] + s0 + w[t - 7] + s1) & M32)
    a, b, c, d, e, f, g, hh = h
    for t in range(64):
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = (hh + S1 + ch + K[t] + w[t]) & M32
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & M32
        a, b, c, d, e, f, g, hh = (t1 + t2) & M32, a, b, c, (d + t1) & M32, e, f, g
    return [(x + y) & M32 for x, y in zip(h, [a, b, c, d, e, f, g, hh])]


def pad(msg_len):
    """FIPS 180-4 5.1.1: a 1 bit, zeros, then the length in bits as 64 bits."""
    zeros = (55 - msg_len) % 64
    return b"\x80" + b"\x00" * zeros + struct.pack(">Q", msg_len * 8)


def sha256(msg, h=None, prefix_len=0, trace=False):
    """h and prefix_len let a caller resume from a known state (length extension)."""
    h = list(IV if h is None else h)
    data = msg + pad(prefix_len + len(msg))
    if trace:
        print(f"chain 0 (IV) : {words(h)}")
    for i in range(0, len(data), 64):
        h = compress(h, data[i:i + 64])
        if trace:
            print(f"chain {i // 64 + 1}      : {words(h)}")
    return struct.pack(">8I", *h)


def words(h):
    return " ".join(f"{x:08x}" for x in h)


if __name__ == "__main__":
    msg = sys.argv[1].encode()
    p = pad(len(msg))
    print(f"message      : {len(msg)} bytes")
    print(f"padding      : {len(p)} bytes = 80, {len(p) - 9} x 00, length {p[-8:].hex()} ({len(msg) * 8} bits)")
    print(f"blocks       : {(len(msg) + len(p)) // 64} x 64 bytes")
    d = sha256(msg, trace=True)
    print(f"digest       : {d.hex()}")
    print(f"hashlib      : {hashlib.sha256(msg).hexdigest()}")
```

---

## Padding, blocks and chaining values

```sh
python3 sha256.py 'abc'
python3 sha256.py 'pay 100 EUR to alice, and this line is long enough for two blocks'
```

```output
message      : 3 bytes
padding      : 61 bytes = 80, 52 x 00, length 0000000000000018 (24 bits)
blocks       : 1 x 64 bytes
chain 0 (IV) : 6a09e667 bb67ae85 3c6ef372 a54ff53a 510e527f 9b05688c 1f83d9ab 5be0cd19
chain 1      : ba7816bf 8f01cfea 414140de 5dae2223 b00361a3 96177a9c b410ff61 f20015ad
digest       : ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
hashlib      : ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
message      : 65 bytes
padding      : 63 bytes = 80, 54 x 00, length 0000000000000208 (520 bits)
blocks       : 2 x 64 bytes
chain 0 (IV) : 6a09e667 bb67ae85 3c6ef372 a54ff53a 510e527f 9b05688c 1f83d9ab 5be0cd19
chain 1      : 512a3655 60bc7a31 4b8c1ab6 de4b266e 76e06ca3 c2b49968 e0136718 ec52d1a1
chain 2      : cf765b05 9f2d66ae 866a1679 ca318364 79405a88 bcd71928 71d6ccd2 f0cbb559
digest       : cf765b059f2d66ae866a1679ca31836479405a88bcd7192871d6ccd2f0cbb559
hashlib      : cf765b059f2d66ae866a1679ca31836479405a88bcd7192871d6ccd2f0cbb559
```

- padding = `80`, zeros, then the length in **bits** (24 = `0x18`, 520 = `0x208`)
- `abc` gives `ba7816bf...`, the FIPS 180-4 example value, and hashlib agrees
- 65 bytes need two blocks, so two compression calls
- the digest **is** the last chaining value: the full internal state, nothing hidden

---

## Generic attacks: preimage vs collision

SHA-256 cut down to its first `n` bits. A preimage search tries inputs until one hits a target; a collision search stops at the first repeat.

```python birthday.py
"""birthday.py: generic attacks on SHA-256 cut down to n bits (hand-written for
crypto02). A preimage takes about 2^n tries, a collision only about 2^(n/2):
the birthday bound. Full SHA-256 has n = 256."""
import hashlib
import sys
import time


def h(i, n):
    d = hashlib.sha256(i.to_bytes(8, "big")).digest()
    return int.from_bytes(d, "big") >> (256 - n)


def preimage(target, n):
    i = 0
    while True:
        i += 1
        if h(i, n) == target:
            return i


def collision(n, start):
    seen = {}
    i = start
    while True:
        i += 1
        v = h(i, n)
        if v in seen:
            return i - start, seen[v], i
        seen[v] = i


n_list = [int(a) for a in sys.argv[1:]] or [16, 20, 24]
print(f"{'bits':>4} {'preimage tries':>15} {'2^n':>10} {'collision tries':>16} {'2^(n/2)':>9}")
for n in n_list:
    target = h(0, n)                # find another input with the same n-bit hash as input 0
    t0 = time.perf_counter()
    p = preimage(target, n)
    tp = time.perf_counter() - t0
    c, a, b = collision(n, 10**9)
    print(f"{n:>4} {p:>15,} {2**n:>10,} {c:>16,} {2**(n // 2):>9,}   (preimage {tp:.1f} s)")
```

---

## The birthday bound, measured

```sh
python3 birthday.py 16 20 24
```

```output
bits  preimage tries        2^n  collision tries   2^(n/2)
  16          27,912     65,536               94       256   (preimage 0.0 s)
  20         288,486  1,048,576              852     1,024   (preimage 0.3 s)
  24       1,409,102 16,777,216            5,076     4,096   (preimage 1.4 s)
```

- collisions come near **2^(n/2)**: 852 tries at 20 bits, 5,076 at 24
- preimages are in the **2^n** range: 1.4 million tries at 24 bits (each row is one random sample, so expect noise)
- the tries are deterministic; the times in brackets depend on your machine
- for full SHA-256: 2^256 for a preimage, 2^128 for a collision

---

## Length extension: the attack code

The server tags messages with `SHA-256(secret || message)`. The attacker loads the tag as the hash state and keeps hashing. Needs `sha256.py` from before in the same folder.

```python length_ext.py
"""length_ext.py: a length-extension forgery against tag = SHA-256(secret || message)
(hand-written for crypto02). The attacker sees one message and its tag, knows
the secret's length (or tries every length), but never the secret itself.
HMAC-SHA-256 (RFC 2104) over the same data is not affected."""
import hashlib
import hmac
import struct

from sha256 import pad, sha256

SECRET = b"k3y-only-the-server-knows"   # demo value; 25 bytes


# ---- the server -------------------------------------------------------------
def naive_tag(msg):
    return hashlib.sha256(SECRET + msg).hexdigest()


def naive_verify(msg, tag):
    return hmac.compare_digest(naive_tag(msg), tag)


def hmac_tag(msg):
    return hmac.new(SECRET, msg, hashlib.sha256).hexdigest()


def hmac_verify(msg, tag):
    return hmac.compare_digest(hmac_tag(msg), tag)


# ---- what the attacker sees on the wire ---------------------------------------
msg = b"to=alice&amount=100"
tag = naive_tag(msg)
print(f"observed message : {msg.decode()}")
print(f"observed tag     : {tag}")

# ---- the attack: resume SHA-256 from the published digest --------------------
extra = b"&to=mallory&amount=1000000"
key_len = len(SECRET)              # in practice: try 1, 2, 3, ... until the server accepts
glue = pad(key_len + len(msg))     # the padding the server's hash used
state = list(struct.unpack(">8I", bytes.fromhex(tag)))
forged_tag = sha256(extra, h=state, prefix_len=key_len + len(msg) + len(glue)).hex()
forged_msg = msg + glue + extra

print(f"glue padding     : {glue.hex()}  ({len(glue)} bytes)")
print(f"forged message   : {forged_msg!r}")
print(f"forged tag       : {forged_tag}")
print(f"naive server     : {'ACCEPTED' if naive_verify(forged_msg, forged_tag) else 'rejected'}")

# ---- the same trick against HMAC -----------------------------------------------
htag = hmac_tag(msg)
state = list(struct.unpack(">8I", bytes.fromhex(htag)))
forged_htag = sha256(extra, h=state, prefix_len=64 + len(msg) + len(pad(64 + len(msg)))).hex()
forged_hmsg = msg + pad(64 + len(msg)) + extra
print(f"HMAC server      : {'ACCEPTED' if hmac_verify(forged_hmsg, forged_htag) else 'rejected'}")
```

---

## Length extension: the forgery is accepted

```sh
python3 length_ext.py
```

```output
observed message : to=alice&amount=100
observed tag     : cfceedfbdd51126888231657932a6d7139197cd2b45be1a3fe2efa0cd2ad4077
glue padding     : 8000000000000000000000000000000000000160  (20 bytes)
forged message   : b'to=alice&amount=100\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01`&to=mallory&amount=1000000'
forged tag       : 8386cca205981c26b4c6053fb16dcba3c7627acbe61614d452867e195a324dda
naive server     : ACCEPTED
HMAC server      : rejected
```

- the glue ends in `0x160` = 352 bits = 25-byte secret + 19-byte message
- the forged message is message + glue + `&to=mallory&amount=1000000`
- the naive server **accepts** it, though the attacker never saw the secret
- HMAC's outer hash stops the trick: **rejected**

---

## Hashes without length extension

```sh
openssl dgst -sha3-256 order.txt
openssl dgst -sha512-256 order.txt
```

```output
SHA3-256(order.txt)= af459d9d797f014fae2b45547d6a65cc4a3ea5c4b97664e61208c95af1d76451
SHA2-512/256(order.txt)= 4423a0f9ecb272d0c4d1acfac8c1c6749ede76a09f859067286f59c005be69b2
```

- SHA-3 (FIPS 202) is a sponge and never outputs its whole state
- SHA-512/256 truncates its state, so a digest is not a state you can resume
- for a MAC, still use **HMAC** (or an AEAD), not a home-made hash construction

Clean up: `rm -rf __pycache__`

---

## Cheat sheet

- a hash maps any input to a fixed-size digest: deterministic, public, **no key**
- avalanche: one input bit changes about half the output bits
- three properties: **preimage**, **second preimage**, **collision** resistance
- generic cost for n bits: about **2^n** for a preimage, **2^(n/2)** for a collision (birthday bound)
- MD5 and SHA-1 collisions are practical: use SHA-256, SHA-512 or SHA-3
- SHA-256 is **Merkle-Damgard**: pad with the length, chain a compression function; the digest is the final state
- so `SHA-256(secret || message)` is forgeable by **length extension**; use **HMAC**
- a digest only helps if it comes from a place the attacker cannot change
- fast hashes are not for passwords

Next: **crypto03**, symmetric encryption.
