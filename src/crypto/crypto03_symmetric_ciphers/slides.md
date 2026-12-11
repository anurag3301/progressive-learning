<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```python file.py  source file (the word after the language is the file name)
  ```sh              commands to type
  ```output          what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with **OpenSSL 3** and **Python 3** (standard library only), plus `xxd`.

```sh
openssl version
python3 --version
```

```output
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
Python 3.12.3
```

Set these once in your shell; every later slide uses them. They are the **public** test key and IVs from NIST SP 800-38A: never use fixed keys or IVs in real code.

```sh
K=2b7e151628aed2a6abf7158809cf4f3c
IV=000102030405060708090a0b0c0d0e0f
CTR=f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff
```

(The recorded run used `set -x`; its `+ command` trace lines are left out of the output blocks.)

---

## AES-128 from scratch (FIPS 197)

Teaching code: slow and not constant time. S-box computed from GF(2^8) inverses, key expansion, then 10 rounds (the last without MixColumns).

```python aes.py
"""AES-128 from scratch, following FIPS 197 (teaching code: slow, not constant time).
usage: python3 aes.py KEYHEX PLAINHEX   prints the state at the start of each round."""
import sys


def xtime(a):                       # multiply by x (i.e. by 2) in GF(2^8)
    a <<= 1
    return (a ^ 0x11B) if a & 0x100 else a


def gmul(a, b):                     # multiply in GF(2^8) mod x^8+x^4+x^3+x+1
    r = 0
    while b:
        if b & 1:
            r ^= a
        a, b = xtime(a), b >> 1
    return r


def make_sbox():                    # S-box = multiplicative inverse, then an affine map
    box = []
    for x in range(256):
        inv = next((y for y in range(1, 256) if gmul(x, y) == 1), 0)
        s = inv
        for i in range(1, 5):       # b ^ rotl(b,1) ^ rotl(b,2) ^ rotl(b,3) ^ rotl(b,4) ^ 0x63
            s ^= ((inv << i) | (inv >> (8 - i))) & 0xFF
        box.append(s ^ 0x63)
    return box


SBOX = make_sbox()


def key_expansion(key):             # 16-byte key -> 11 round keys of 16 bytes
    w = [list(key[i:i + 4]) for i in range(0, 16, 4)]
    rcon = 1
    for i in range(4, 44):
        t = list(w[i - 1])
        if i % 4 == 0:
            t = t[1:] + t[:1]                       # RotWord
            t = [SBOX[b] for b in t]                # SubWord
            t[0] ^= rcon
            rcon = xtime(rcon)
        w.append([a ^ b for a, b in zip(w[i - 4], t)])
    return [sum(w[r * 4:r * 4 + 4], []) for r in range(11)]


def sub_bytes(s):
    return [SBOX[b] for b in s]


def shift_rows(s):                  # state is column-major: s[r + 4c]
    return [s[r + 4 * ((c + r) % 4)] for c in range(4) for r in range(4)]


def mix_columns(s):
    out = []
    for c in range(4):
        a = s[4 * c:4 * c + 4]
        out += [gmul(a[0], 2) ^ gmul(a[1], 3) ^ a[2] ^ a[3],
                a[0] ^ gmul(a[1], 2) ^ gmul(a[2], 3) ^ a[3],
                a[0] ^ a[1] ^ gmul(a[2], 2) ^ gmul(a[3], 3),
                gmul(a[0], 3) ^ a[1] ^ a[2] ^ gmul(a[3], 2)]
    return out


def add_round_key(s, k):
    return [a ^ b for a, b in zip(s, k)]


def encrypt_block(key, block, trace=False):
    rk = key_expansion(key)
    s = add_round_key(list(block), rk[0])
    for r in range(1, 11):
        if trace:
            print(f"round[{r:2}].start  {bytes(s).hex()}")
        s = shift_rows(sub_bytes(s))
        if r != 10:                 # the last round has no MixColumns
            s = mix_columns(s)
        s = add_round_key(s, rk[r])
    return bytes(s)


if __name__ == "__main__":
    key, pt = bytes.fromhex(sys.argv[1]), bytes.fromhex(sys.argv[2])
    print(f"S-box[0x00]={SBOX[0]:02x} S-box[0x53]={SBOX[0x53]:02x}")
    print(f"key     {key.hex()}")
    print(f"input   {pt.hex()}")
    ct = encrypt_block(key, pt, trace=True)
    print(f"output  {ct.hex()}")
```

---

## Check it against the standard and OpenSSL

Key and plaintext from FIPS 197, appendix C.1; then one raw AES block from OpenSSL.

```sh
python3 aes.py 000102030405060708090a0b0c0d0e0f 00112233445566778899aabbccddeeff
printf '00112233445566778899aabbccddeeff' | xxd -r -p | openssl enc -aes-128-ecb -K 000102030405060708090a0b0c0d0e0f -nopad | xxd -p
```

```output
S-box[0x00]=63 S-box[0x53]=ed
key     000102030405060708090a0b0c0d0e0f
input   00112233445566778899aabbccddeeff
round[ 1].start  00102030405060708090a0b0c0d0e0f0
round[ 2].start  89d810e8855ace682d1843d8cb128fe4
round[ 3].start  4915598f55e5d7a0daca94fa1f0a63f7
round[ 4].start  fa636a2825b339c940668a3157244d17
round[ 5].start  247240236966b3fa6ed2753288425b6c
round[ 6].start  c81677bc9b7ac93b25027992b0261996
round[ 7].start  c62fe109f75eedc3cc79395d84f9cf5d
round[ 8].start  d1876c0f79c4300ab45594add66ff41f
round[ 9].start  fde3bad205e5d0d73547964ef1fe37f1
round[10].start  bd6e7c3df2b5779e0b61216e8b10b689
output  69c4e0d86a7b0430d8cdb78070b4c55a
69c4e0d86a7b0430d8cdb78070b4c55a
```

- S-box[0x00] = `63`, S-box[0x53] = `ed`, as in FIPS 197
- round 1 starts with plaintext XOR key (`00 11 ...` XOR `00 01 ...` = `00 10 ...`)
- output `69c4e0d8...c55a` is the ciphertext in the standard, and OpenSSL prints the same 16 bytes

---

## ECB: equal blocks in, equal blocks out

```sh
printf 'ATTACK AT DAWN!!ATTACK AT DAWN!!RETREAT AT NOON!' > blocks.txt
xxd -c 16 blocks.txt
openssl enc -aes-128-ecb -K $K -nopad -in blocks.txt | xxd -c 16 -p
```

```output
00000000: 4154 5441 434b 2041 5420 4441 574e 2121  ATTACK AT DAWN!!
00000010: 4154 5441 434b 2041 5420 4441 574e 2121  ATTACK AT DAWN!!
00000020: 5245 5452 4541 5420 4154 204e 4f4f 4e21  RETREAT AT NOON!
541ff0c92b9251ae06c624c4a8ab2a85
541ff0c92b9251ae06c624c4a8ab2a85
806c4044830798bf4226d7a3cccdc951
```

- three 16-byte blocks, the first two identical
- ECB encrypts each block on its own, so ciphertext blocks 1 and 2 are identical too (`541f...`)
- the eavesdropper cannot read the message, but sees that it repeats

---

## A padlock picture to encrypt

A 192 x 128 grayscale image, one byte per pixel; each row is exactly 12 AES blocks. The helper also wraps raw pixels as PNG and counts distinct blocks.

```python img.py
"""Tiny image helper for the ECB demo (std only).
  python3 img.py make lock.raw          draw a 192x128 grayscale padlock, 1 byte per pixel
  python3 img.py png in.raw out.png     wrap raw pixels (first 192*128 bytes) as a PNG
  python3 img.py blocks in.raw          count 16-byte blocks and distinct blocks"""
import struct
import sys
import zlib

W, H = 192, 128          # 192 = 12 AES blocks per pixel row, so blocks never straddle rows


def make():
    px = bytearray(W * H)
    for y in range(H):
        for x in range(W):
            v = 0xE0                                            # light background
            in_body = 56 <= x < 136 and 56 <= y < 116
            dx, dy = x - 96, y - 56
            r2 = dx * dx + dy * dy
            in_shackle = y < 60 and 24 * 24 <= r2 < 36 * 36 and y >= 16
            in_shackle |= (60 <= x < 72 or 120 <= x < 132) and 56 <= y < 60
            if in_shackle:
                v = 0x60                                        # grey shackle
            if in_body:
                v = 0x30                                        # dark body
                kx, ky = x - 96, y - 78
                if kx * kx + ky * ky < 64 or (abs(kx) < 3 and 0 <= ky < 22):
                    v = 0xE0                                    # keyhole
            px[y * W + x] = v
    return bytes(px)


def png(raw, path):
    raw = raw[:W * H]
    rows = b"".join(b"\x00" + raw[y * W:(y + 1) * W] for y in range(H))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 0, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")
    open(path, "wb").write(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "make":
        open(sys.argv[2], "wb").write(make())
    elif cmd == "png":
        png(open(sys.argv[2], "rb").read(), sys.argv[3])
    elif cmd == "blocks":
        d = open(sys.argv[2], "rb").read()[:W * H]
        blocks = [d[i:i + 16] for i in range(0, len(d), 16)]
        print(f"{sys.argv[2]}: {len(blocks)} blocks, {len(set(blocks))} distinct")
```

---

## The ECB padlock

Encrypt the raw pixels with ECB, CBC and CTR, count distinct blocks, and turn each result back into a PNG. (`run.sh` writes the PNGs to `../assets/` for the video; create that folder first with `mkdir -p ../assets`, or change the path.)

```sh
python3 img.py make lock.raw
openssl enc -aes-128-ecb -K $K -nopad -in lock.raw -out lock.ecb
openssl enc -aes-128-cbc -K $K -iv $IV -nopad -in lock.raw -out lock.cbc
openssl enc -aes-128-ctr -K $K -iv $CTR -in lock.raw -out lock.ctr
ls -l lock.raw lock.ecb lock.cbc lock.ctr
python3 img.py blocks lock.raw
python3 img.py blocks lock.ecb
python3 img.py blocks lock.cbc
for f in raw ecb cbc ctr; do python3 img.py png lock.$f ../assets/lock_$f.png; done
```

```output
-rw-r--r-- 1 anurag anurag 24576 Dec 11 07:04 lock.cbc
-rw-r--r-- 1 anurag anurag 24576 Dec 11 07:04 lock.ctr
-rw-r--r-- 1 anurag anurag 24576 Dec 11 07:04 lock.ecb
-rw-r--r-- 1 anurag anurag 24576 Dec 11 07:04 lock.raw
lock.raw: 1536 blocks, 44 distinct
lock.ecb: 1536 blocks, 44 distinct
lock.cbc: 1536 blocks, 1536 distinct
```

- the picture is 1536 blocks but only **44 distinct**: large flat areas
- ECB keeps exactly **44 distinct** blocks: every equality survives, so `lock_ecb.png` still shows the padlock
- CBC gives **1536 distinct** blocks: `lock_cbc.png` (and `lock_ctr.png`) look like noise
- all four files are 24576 bytes: `-nopad` for ECB/CBC (the size is a multiple of 16), and CTR never pads

---

## Padding: CBC pads to whole blocks, CTR does not

```sh
printf 'hello' | openssl enc -aes-128-cbc -K $K -iv $IV | wc -c
printf '0123456789abcdef' | openssl enc -aes-128-cbc -K $K -iv $IV | wc -c
printf 'hello' | openssl enc -aes-128-cbc -K $K -iv $IV | openssl enc -d -aes-128-cbc -K $K -iv $IV -nopad | xxd
printf 'hello' | openssl enc -aes-128-ctr -K $K -iv $CTR | wc -c
```

```output
16
32
00000000: 6865 6c6c 6f0b 0b0b 0b0b 0b0b 0b0b 0b0b  hello...........
5
```

- PKCS#7: 11 bytes missing, so eleven bytes of value `0b`
- exactly 16 bytes in still gives 32 out: a full extra block of padding
- CTR is a stream cipher: 5 bytes in, 5 bytes out
- if a receiver's padding check can be observed, it becomes a **padding oracle**

---

## CBC: a new IV gives a new ciphertext

```txt order.txt
pay 100 EUR to alice
```

```sh
cat order.txt
openssl enc -aes-128-cbc -K $K -iv $IV -in order.txt | xxd -p
openssl enc -aes-128-cbc -K $K -iv 0f0e0d0c0b0a09080706050403020100 -in order.txt | xxd -p
```

```output
pay 100 EUR to alice
15c98d8c67fe4f1bfad73ff01edaf64d02ea658bb62793bf7d2e951dd0cc
40fd
c85c301985e667ce1be3a6e4c9aca51702a70950d626e74161be2cde2899
9ca0
```

- same key, same message, two IVs: the ciphertexts share nothing
- 21 bytes of plaintext become 32 bytes (two blocks); `xxd -p` wraps after 30 bytes
- real code uses a fresh **random** IV for every message

---

## CBC is malleable: 100 becomes 900

A byte tool for the attacks: `flip` XORs one byte in place, `xor` XORs files together.

```python xor.py
"""Byte tools for the malleability and nonce-reuse demos (std only).
  python3 xor.py flip FILE OFFSET MASKHEX   XOR one byte of FILE in place
  python3 xor.py xor A B [C]                print A ^ B (^ C) as text, shortest length"""
import sys

if sys.argv[1] == "flip":
    path, off, mask = sys.argv[2], int(sys.argv[3]), int(sys.argv[4], 16)
    d = bytearray(open(path, "rb").read())
    d[off] ^= mask
    open(path, "wb").write(d)
elif sys.argv[1] == "xor":
    parts = [open(p, "rb").read() for p in sys.argv[2:]]
    n = min(len(p) for p in parts)
    out = bytearray(n)
    for p in parts:
        for i in range(n):
            out[i] ^= p[i]
    sys.stdout.write(out.decode("latin-1").replace("\x00", "."))
    sys.stdout.write("\n" if not out.endswith(b"\n") else "")
```

```txt memo.txt
To: bank, ref 7
pay 100 EUR to alice
```

```sh
cat memo.txt
openssl enc -aes-128-cbc -K $K -iv $IV -in memo.txt -out memo.cbc
python3 xor.py flip memo.cbc 4 08
openssl enc -d -aes-128-cbc -K $K -iv $IV -in memo.cbc | xxd
```

```output
To: bank, ref 7
pay 100 EUR to alice
00000000: c14e c1ae fbc3 58f3 564f 3db8 3746 f94e  .N....X.VO=.7F.N
00000010: 7061 7920 3930 3020 4555 5220 746f 2061  pay 900 EUR to a
00000020: 6c69 6365 0a                             lice.
```

- the first line is exactly 16 bytes, so `pay 100...` starts block 2
- XOR byte 4 of ciphertext block 1 with `08`: plaintext block 2 gets the same flip, `1` (0x31) becomes `9` (0x39)
- block 1 decrypts to garbage, but the padding is still valid: **no error**

---

## CTR: test vector, then a clean bit flip

The NIST SP 800-38A F.5.1 vector, then the same attack on the order:

```sh
printf '6bc1bee22e409f96e93d7e117393172a' | xxd -r -p | openssl enc -aes-128-ctr -K $K -iv $CTR | xxd -p
openssl enc -aes-128-ctr -K $K -iv $CTR -in order.txt -out order.ctr
python3 xor.py flip order.ctr 4 08
openssl enc -d -aes-128-ctr -K $K -iv $CTR -in order.ctr
```

```output
874d6191b620e3261bef6864990db6ce
pay 900 EUR to alice
```

- `874d6191...` matches the standard's first ciphertext block
- ciphertext = plaintext XOR keystream, so flipping ciphertext byte 4 flips **only** plaintext byte 4
- no garbage, no error, no trace: CTR is even more malleable than CBC

---

## CTR nonce reuse

Two messages, same key, same counter block: the keystream cancels out.

```txt secret.txt
meet at gate 9, bring the key
```

```sh
cat secret.txt
openssl enc -aes-128-ctr -K $K -iv $CTR -in order.txt -out c1
openssl enc -aes-128-ctr -K $K -iv $CTR -in secret.txt -out c2
python3 xor.py xor c1 c2 order.txt
```

```output
meet at gate 9, bring the key
meet at gate 9, bring
```

- `c1 ^ c2` = `order ^ secret`; XOR in the known order and the secret appears
- it stops after 21 bytes because the known message is only 21 bytes long
- under one key, a nonce must **never** repeat

---

## Speed: AES-NI on and off

`OPENSSL_ia32cap` masks CPU features (bit 57 = AES-NI, bit 33 = PCLMULQDQ):

```sh
grep -o -m1 -w aes /proc/cpuinfo
openssl speed -elapsed -seconds 2 -bytes 16384 -evp aes-128-ctr 2>/dev/null | tail -1
OPENSSL_ia32cap="~0x200000200000000" openssl speed -elapsed -seconds 2 -bytes 16384 -evp aes-128-ctr 2>/dev/null | tail -1
```

```output
aes
AES-128-CTR   10298155.01k
AES-128-CTR     762134.53k
```

- figures are thousands of bytes per second on 16 KiB buffers: about **10.3 GB/s** with AES-NI, **0.76 GB/s** without, about 13x slower
- your numbers depend on the CPU; this run was on Ubuntu 24.04 under WSL
- hardware AES is also safer: table-based software AES can leak the key through cache timing

Clean up: `rm -f blocks.txt lock.raw lock.ecb lock.cbc lock.ctr memo.cbc order.ctr c1 c2`

---

## Cheat sheet

- a **block cipher** is a keyed permutation; AES: 16-byte blocks, 128/192/256-bit keys, 10/12/14 rounds
- a round: **SubBytes**, **ShiftRows**, **MixColumns**, **AddRoundKey** (the last round skips MixColumns)
- **ECB** leaks every repeated block: never use it for real data
- **CBC** needs a fresh random IV and padding; padding errors can become an oracle
- **CTR** is a stream cipher: no padding, parallel, but the nonce must never repeat
- a repeated CTR nonce leaks `plaintext1 XOR plaintext2`
- CBC and CTR are **malleable**: we turned 100 into 900 without the key
- encryption is not authentication: use an AEAD (AES-GCM, ChaCha20-Poly1305)

Next: **crypto04**, MACs and authenticated encryption.
