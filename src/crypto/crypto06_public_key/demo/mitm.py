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
