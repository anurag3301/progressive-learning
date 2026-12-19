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
