"""crypto04 demo 1: HMAC-SHA256 from its definition (RFC 2104), checked against
RFC 4231 test case 2 and Python's hmac module; then a changed order fails to verify."""
import hashlib
import hmac

from common import MACKEY, ORDER

B = 64                                            # SHA-256 block size in bytes


def my_hmac(key: bytes, msg: bytes) -> bytes:
    if len(key) > B:
        key = hashlib.sha256(key).digest()
    key = key.ljust(B, b"\x00")
    ipad = bytes(k ^ 0x36 for k in key)
    opad = bytes(k ^ 0x5C for k in key)
    inner = hashlib.sha256(ipad + msg).digest()
    return hashlib.sha256(opad + inner).digest()


key, msg = b"Jefe", b"what do ya want for nothing?"      # RFC 4231, test case 2
print("mine    ", my_hmac(key, msg).hex())
print("hmac    ", hmac.new(key, msg, hashlib.sha256).hexdigest())

tag = my_hmac(MACKEY, ORDER)
print("order   ", ORDER.decode().strip(), "  tag", tag.hex()[:24] + "...")
forged = ORDER.replace(b"100", b"900")
ok = hmac.compare_digest(my_hmac(MACKEY, forged), tag)   # constant-time compare
print("forged  ", forged.decode().strip(), "  verify:", "OK" if ok else "REJECTED")
