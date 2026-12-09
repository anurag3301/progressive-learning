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
