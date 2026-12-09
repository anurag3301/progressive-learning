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
