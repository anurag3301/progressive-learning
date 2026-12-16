<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `openssl` and `python3` with the `cryptography` package (Ubuntu: `python3-cryptography`). These outputs come from a small VPS: Ubuntu 24.04, **OpenSSL 3.0.13**, **Python 3.12**, **cryptography 41.0.7** (x86-64). libsodium is not needed: X25519 comes from OpenSSL.

```sh
openssl version
python3 --version
python3 -c 'import cryptography; print("cryptography", cryptography.__version__)'
```

```output
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
Python 3.12.3
cryptography 41.0.7
```

Keys are random by design: your hex values and timings will differ.

---

## Diffie-Hellman: tiny numbers, then a real group

The same five lines of maths twice: with p = 23, then with the 2048-bit `ffdhe2048` group from RFC 7919, which OpenSSL exports for us.

```python dh_toy.py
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
```

---

## Diffie-Hellman: run it

```sh
openssl genpkey -genparam -algorithm DH -pkeyopt group:ffdhe2048 -out ffdhe2048.pem
python3 dh_toy.py ffdhe2048.pem
```

```output
--- toy group: p = 23, g = 5
Alice: secret a =  6, sends A = 5^6 mod 23 = 8
Bob:   secret b = 15, sends B = 5^15 mod 23 = 19
Alice computes B^a mod p = 2
Bob   computes A^b mod p = 2
powers of 5 mod 23: [5, 2, 10, 4, 20, 8, 17, 16, 11, 9, 22, 18, 21, 13, 19, 3, 15, 6, 7, 12, 14, 1]
--- real group: ffdhe2048 (RFC 7919)
p has 2048 bits, g = 2
p = 0xffffffffffffffffadf85458a2bb4a9a...ffffffffffffffff
A = 0x8dfe0e756c431b3722169144...  (2048 bits)
B = 0xe484a52a6632784cd436fc4e...  (2048 bits)
shared secrets equal: True (2045 bits)
```

- Alice and Bob both get **2**; only 23, 5, 8 and 19 crossed the wire.
- The powers of 5 mod 23 hit every value 1..22 once, in no visible order.
- The real prime starts and ends with 64 one bits; the shared secrets match.

---

## The discrete log, by brute force

`primes.py` is a small Miller-Rabin test shared by `dlog.py` and `factor.py`.

```python primes.py
# primes.py: Miller-Rabin with fixed bases (exact for n < 3.3e24), used by dlog.py and factor.py.
def is_prime(n):
    if n < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True
```

```python dlog.py
# dlog.py: brute-force discrete logarithms (find x with g^x = A mod p)
# for primes of growing size. Every 4 more bits means about 16x more work.
import random
import time

from primes import is_prime

rng = random.Random(6)
for bits in (16, 20, 24):
    p = (1 << bits) - 1
    while not is_prime(p):
        p -= 2
    g = 3
    x = rng.randrange(p // 2, p - 1)           # the secret
    A = pow(g, x, p)                           # what an eavesdropper sees
    t0 = time.perf_counter()
    y, cur = 0, 1
    while cur != A:                            # try g^0, g^1, g^2, ...
        cur = cur * g % p
        y += 1
    ms = (time.perf_counter() - t0) * 1000
    print(f"{bits}-bit p = {p:>8}: found x = {y:>8} after {y:>8} steps, {ms:8.1f} ms"
          f"  (check: g^x == A: {pow(g, y, p) == A})")
print("2048-bit p: about 2^2048 steps this way; the best known attack (the number")
print("field sieve) is far faster; NIST rates 2048 bits at about 112-bit security")
```

---

## Brute force: every 4 bits cost about 16x

```sh
python3 dlog.py
```

```output
16-bit p =    65521: found x =     4156 after     4156 steps,      5.5 ms  (check: g^x == A: True)
20-bit p =  1048573: found x =    38703 after    38703 steps,     36.8 ms  (check: g^x == A: True)
24-bit p = 16777213: found x =  1302646 after  1302646 steps,    496.0 ms  (check: g^x == A: True)
2048-bit p: about 2^2048 steps this way; the best known attack (the number
field sieve) is far faster; NIST rates 2048 bits at about 112-bit security
```

- Steps grow with the size of p; times were measured on a small VPS.
- The number field sieve is much faster than this loop for big p, which is why 2048-bit groups give about 112-bit security, not 2048.

---

## Textbook RSA

```python rsa_toy.py
# rsa_toy.py: textbook RSA with tiny primes, and why textbook RSA is not enough.
p, q = 61, 53
n = p * q                      # public modulus
phi = (p - 1) * (q - 1)        # secret: needs the factors
e = 17                         # public exponent
d = pow(e, -1, phi)            # private exponent: e*d = 1 mod phi
print(f"p = {p}, q = {q}, n = p*q = {n}, phi = {phi}")
print(f"public key (n, e) = ({n}, {e}), private d = {d}, e*d mod phi = {e * d % phi}")

m = 65
c = pow(m, e, n)
print(f"encrypt m = {m}: c = m^e mod n = {c}")
print(f"decrypt:   c^d mod n = {pow(c, d, n)}")

s = pow(m, d, n)
print(f"sign m = {m}: s = m^d mod n = {s}; verify s^e mod n = {pow(s, e, n)}")

print("--- problem 1: deterministic")
for vote in (2, 3):
    print(f"enc({vote}) = {pow(vote, e, n)}  (anyone can encrypt both guesses and compare)")

print("--- problem 2: malleable")
c2 = pow(2, e, n)
forged = c * c2 % n
print(f"enc(65) * enc(2) mod n = {forged}; decrypts to {pow(forged, d, n)} = 65 * 2")
```

```sh
python3 rsa_toy.py
```

```output
p = 61, q = 53, n = p*q = 3233, phi = 3120
public key (n, e) = (3233, 17), private d = 2753, e*d mod phi = 1
encrypt m = 65: c = m^e mod n = 2790
decrypt:   c^d mod n = 65
sign m = 65: s = m^d mod n = 588; verify s^e mod n = 65
--- problem 1: deterministic
enc(2) = 1752  (anyone can encrypt both guesses and compare)
enc(3) = 1211  (anyone can encrypt both guesses and compare)
--- problem 2: malleable
enc(65) * enc(2) mod n = 3017; decrypts to 130 = 65 * 2
```

- `pow(e, -1, phi)` computes the private exponent (Python 3.8+).
- Deterministic: anyone can encrypt guesses and compare. Malleable: 3017 decrypts to 130 = 65 * 2.

---

## Factoring toy moduli

```python factor.py
# factor.py: break toy RSA moduli by trial division. Knowing p and q gives d.
import random
import time

from primes import is_prime


def prime(bits, rng):
    while True:
        x = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(x):
            return x


rng = random.Random(6)
for bits in (32, 40, 48):
    p, q = prime(bits // 2, rng), prime(bits // 2, rng)
    n = p * q
    t0 = time.perf_counter()
    f = 3
    while n % f:
        f += 2
    ms = (time.perf_counter() - t0) * 1000
    d = pow(65537, -1, (f - 1) * (n // f - 1))
    print(f"{bits}-bit n = {n:>15}: factor {f:>8} found in {ms:8.1f} ms -> d = {d}")
```

```sh
python3 factor.py
```

```output
32-bit n =      2085462839: factor    32797 found in      3.1 ms -> d = 711265337
40-bit n =    470183447549: factor   547241 found in     50.9 ms -> d = 357194004353
48-bit n = 178284173768431: factor 11626357 found in   1305.6 ms -> d = 61510030112249
```

- Once a factor is found, `d` follows from one `pow`.
- Trial division stops being practical a few bits later; real moduli have 2048 bits or more.

---

## A real RSA-2048 key

```python rsa_real.py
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
```

```sh
openssl genpkey -quiet -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out rsa.pem
openssl pkey -in rsa.pem -text -noout | grep -E -A3 '^(Private-Key|modulus|publicExponent)'
python3 rsa_real.py rsa.pem
```

```output
Private-Key: (2048 bit, 2 primes)
modulus:
    00:c1:39:e6:ea:fc:60:e3:d3:15:86:db:69:ae:42:
    01:0c:bc:67:1e:07:51:05:1b:29:e2:95:d8:52:a5:
    da:b6:5c:f1:1a:d6:91:70:64:40:cf:3f:65:da:ae:
--
publicExponent: 65537 (0x10001)
privateExponent:
    0b:80:c4:6f:f9:cd:54:d2:c4:a5:ce:1b:18:fe:21:
    ec:dd:ac:6f:db:b4:a5:8e:ab:ec:2a:ca:81:85:11:
n: 2048 bits, e = 65537
p: 1024 bits, q: 1024 bits, p*q == n: True
e*d mod lcm(p-1, q-1) = 1
OAEP ciphertext: 256 bytes; same message twice gives same bytes: False
decrypts to: b'yes'
```

- `e = 65537` (0x10001): only two bits set, so encrypt and verify are fast.
- OAEP is randomized: the same message gives a different 256-byte ciphertext each time.

---

## Elliptic curves: a toy curve mod 17

```python ec_toy.py
# ec_toy.py: elliptic-curve arithmetic on a tiny curve, y^2 = x^3 + 2x + 2 mod 17.
p, a, b = 17, 2, 2
G = (5, 1)
O = None                                   # the point at infinity (the identity)


def add(P, Q):
    if P is O:
        return Q
    if Q is O:
        return P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return O                           # P + (-P) = O
    if P == Q:
        s = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p   # tangent slope
    else:
        s = (y2 - y1) * pow(x2 - x1, -1, p) % p          # chord slope
    x3 = (s * s - x1 - x2) % p
    return (x3, (s * (x1 - x3) - y1) % p)


def mul(k, P):                             # double-and-add: k*P in O(log k) steps
    R = O
    while k:
        if k & 1:
            R = add(R, P)
        P = add(P, P)
        k >>= 1
    return R


pts = [(x, y) for x in range(p) for y in range(p) if (y * y - x**3 - a * x - b) % p == 0]
print(f"curve y^2 = x^3 + {a}x + {b} mod {p}: {len(pts)} points + infinity")
print("multiples of G = (5, 1):")
for k in range(1, 20):
    print(f"  {k:2}G = {mul(k, G)}")
alice, bob = 3, 10                         # secret scalars
A, B = mul(alice, G), mul(bob, G)
print(f"Alice: secret {alice}, sends A = {alice}G = {A}")
print(f"Bob:   secret {bob}, sends B = {bob}G = {B}")
print(f"Alice: {alice}*B = {mul(alice, B)}   Bob: {bob}*A = {mul(bob, A)}")
```

---

## The toy curve: run it

```sh
python3 ec_toy.py
```

```output
curve y^2 = x^3 + 2x + 2 mod 17: 18 points + infinity
multiples of G = (5, 1):
   1G = (5, 1)
   2G = (6, 3)
   3G = (10, 6)
   4G = (3, 1)
   5G = (9, 16)
   6G = (16, 13)
   7G = (0, 6)
   8G = (13, 7)
   9G = (7, 6)
  10G = (7, 11)
  11G = (13, 10)
  12G = (0, 11)
  13G = (16, 4)
  14G = (9, 1)
  15G = (3, 16)
  16G = (10, 11)
  17G = (6, 14)
  18G = (5, 16)
  19G = None
Alice: secret 3, sends A = 3G = (10, 6)
Bob:   secret 10, sends B = 10G = (7, 11)
Alice: 3*B = (13, 10)   Bob: 10*A = (13, 10)
```

- 19G is the point at infinity (`None` here): G has order 19.
- ECDH: 3 * (10G) and 10 * (3G) are both (13, 10).

---

## X25519 from RFC 7748

The ladder and the clamping are transcribed from RFC 7748 section 5; the keys are the RFC's own test vector (section 6.1). Teaching code only: Python integers are not constant time.

```python x25519_scratch.py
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
```

---

## X25519 from scratch: checked

```sh
python3 x25519_scratch.py
```

```output
RFC 7748 6.1 Alice public: 8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a
RFC 7748 6.1 Bob public:   de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f
shared, Alice side:        4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742
shared, Bob side:          4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742
matches the RFC's K: True
random keys where scratch == OpenSSL: 100/100
```

- The public keys and the shared secret K equal the values printed in the RFC.
- 100 random OpenSSL keys: the scratch ladder gives the same public key every time.

---

## A real exchange, HKDF and an AEAD

```python exchange.py
# exchange.py: an X25519 key exchange, then HKDF turns the shared secret into a key.
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat


def raw(pub):
    return pub.public_bytes(Encoding.Raw, PublicFormat.Raw)


def session_key(shared: bytes) -> bytes:
    # never use the raw shared secret as a key: hash it into one with a KDF
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None,
                info=b"crypto06 demo v1").derive(shared)


alice = X25519PrivateKey.generate()      # 32 random bytes from the OS CSPRNG
bob = X25519PrivateKey.generate()
print("Alice public:", raw(alice.public_key()).hex())
print("Bob public:  ", raw(bob.public_key()).hex())

s_alice = alice.exchange(bob.public_key())   # only public keys crossed the wire
s_bob = bob.exchange(alice.public_key())
print("shared (Alice):", s_alice.hex())
print("shared (Bob):  ", s_bob.hex())

k = session_key(s_alice)
nonce = bytes(12)                        # fine once: this key is used for one message
ct = ChaCha20Poly1305(k).encrypt(nonce, b"meet at noon", None)
print("Alice sends:", ct.hex())
print("Bob reads:  ", ChaCha20Poly1305(session_key(s_bob)).decrypt(nonce, ct, None))
```

```sh
python3 exchange.py
```

```output
Alice public: a493326c0a421db1cc4897fb1cec3c5d550c0030f25eafb41a2da2804d4db83b
Bob public:   5714e13862924c0e535b896f15bb14c8b00087b6729c1da43fd4072ea6aa3c25
shared (Alice): 1ef9224ec609c9b0412ff7e45cf3441e359b1df613078210365cec1deb3cce0f
shared (Bob):   1ef9224ec609c9b0412ff7e45cf3441e359b1df613078210365cec1deb3cce0f
Alice sends: b1df152a6fedfee2a60cf1cf9bea09324c1b47c20089bf60a048dd87
Bob reads:   b'meet at noon'
```

- Never use the raw shared secret as a key: HKDF-SHA256 turns it into one, bound to a context string.

---

## The same with the OpenSSL command line

```sh
openssl genpkey -algorithm X25519 -out alice.pem
openssl genpkey -algorithm X25519 -out bob.pem
openssl pkey -in alice.pem -pubout -out alice.pub
openssl pkey -in bob.pem -pubout -out bob.pub
cat alice.pub
openssl pkeyutl -derive -inkey alice.pem -peerkey bob.pub | od -An -tx1
openssl pkeyutl -derive -inkey bob.pem -peerkey alice.pub | od -An -tx1
wc -c < alice.pem; wc -c < rsa.pem
```

```output
-----BEGIN PUBLIC KEY-----
MCowBQYDK2VuAyEA7pOGpW82roahKRau8qEa/W8rf+i1q+Ww0mgA+twxpiY=
-----END PUBLIC KEY-----
 0e ca 3e 92 77 ff f0 1e e5 e6 1f f1 5b 80 54 e5
 2a 6a 34 6b 90 06 2a 26 60 c1 a6 01 07 0f c5 6a
 0e ca 3e 92 77 ff f0 1e e5 e6 1f f1 5b 80 54 e5
 2a 6a 34 6b 90 06 2a 26 60 c1 a6 01 07 0f c5 6a
119
1704
```

- Both sides derive the same 32 bytes.
- The public key file is a 12-byte header (the X25519 OID) plus the 32-byte key, in base64.
- The X25519 private key file is 119 bytes; the RSA-2048 one is 1704.

---

## Why Diffie-Hellman alone is not enough

```python mitm.py
# mitm.py: unauthenticated Diffie-Hellman. Mallory sits on the wire and swaps the
# public keys; Alice and Bob each share a key with Mallory, not with each other.
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat


def raw(pub):
    return pub.public_bytes(Encoding.Raw, PublicFormat.Raw).hex()[:16] + "..."


alice, bob = X25519PrivateKey.generate(), X25519PrivateKey.generate()
m1, m2 = X25519PrivateKey.generate(), X25519PrivateKey.generate()

print("Alice sends", raw(alice.public_key()), "-> Mallory forwards", raw(m1.public_key()), "to Bob")
print("Bob sends  ", raw(bob.public_key()), "-> Mallory forwards", raw(m2.public_key()), "to Alice")
ka = alice.exchange(m2.public_key())         # Alice thinks this is Bob's key
kb = bob.exchange(m1.public_key())           # Bob thinks this is Alice's key
print("Alice's key:", ka.hex()[:16], " Mallory's copy:", m2.exchange(alice.public_key()).hex()[:16])
print("Bob's key:  ", kb.hex()[:16], " Mallory's copy:", m1.exchange(bob.public_key()).hex()[:16])
print("Alice and Bob share a key:", ka == kb)
```

```sh
python3 mitm.py
```

```output
Alice sends 470ba3df7c3deb4e... -> Mallory forwards 74366e80f884475e... to Bob
Bob sends   06d6e59da7e56747... -> Mallory forwards 4f9971117552b7d6... to Alice
Alice's key: 0a7ef3bcb4dd2547  Mallory's copy: 0a7ef3bcb4dd2547
Bob's key:   f29aed372d0ed4c2  Mallory's copy: f29aed372d0ed4c2
Alice and Bob share a key: False
```

- Each side shares a key with Mallory, not with the other. The fix is authenticated public keys: signatures and certificates (next crypto video).

---

## Speed

```sh
openssl speed -seconds 2 rsa2048 2>/dev/null | tail -2
openssl speed -seconds 2 ecdhx25519 2>/dev/null | tail -2
openssl speed -seconds 2 ffdh2048 2>/dev/null | tail -2
```

```output
                  sign    verify    sign/s verify/s
rsa 2048 bits 0.001017s 0.000024s    982.8  42390.0
                              op      op/s
 253 bits ecdh (X25519)   0.0000s  23303.5
                       op     op/s
2048 bits ffdh   0.0005s   2090.8
```

- Measured on a small VPS (2 vCPU Xeon E5-2680 v4); your numbers will differ.
- RSA verifies far faster than it signs; X25519 is about ten times faster than 2048-bit finite-field DH.

---

## Cheat sheet

- Public-key crypto solves key distribution: publish the public key, never move the private one.
- Diffie-Hellman: `g^a`, `g^b` in public, `g^(ab)` shared; security rests on the discrete log.
- RSA: `n = p*q`, `d = e^-1 mod lcm(p-1, q-1)`; security rests on factoring.
- Never use textbook RSA: **OAEP** for encryption, **PSS** for signatures, via a library.
- Elliptic curves give about 128-bit security with 32-byte keys (X25519, RFC 7748).
- Always run the shared secret through a KDF such as **HKDF** before using it as a key.
- Unauthenticated DH falls to a man in the middle: authenticate the public keys.
- Real protocols are hybrid: public-key crypto once, then an AEAD for the data (TLS 1.3 uses ephemeral ECDHE).

Next: **crypto07_signatures_pki**, signatures and certificates.
