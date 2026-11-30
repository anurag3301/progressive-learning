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
