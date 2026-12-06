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
