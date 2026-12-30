# crypto11: in real code, use the compare function your library already has.
import hashlib
import hmac

key = b"a key for this demo only"
good = hmac.new(key, b"pay 10 euros", hashlib.sha256).digest()
bad = hmac.new(key, b"pay 9999 euros", hashlib.sha256).digest()

print("right tag:", hmac.compare_digest(good, good))
print("wrong tag:", hmac.compare_digest(good, bad))
