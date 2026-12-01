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
