# tamper.py: change one byte inside a certificate's signed part (the subject name),
# keep everything else, including the signature. usage: python3 tamper.py in.crt out.crt
import base64
import sys

pem = open(sys.argv[1]).read()
b64 = "".join(l for l in pem.splitlines() if "-----" not in l)
der = bytearray(base64.b64decode(b64))
i = der.find(b"server.test")          # first occurrence: the subject CN
der[i + len("server.tes")] = ord("u")    # server.test -> server.tesu
out = base64.encodebytes(bytes(der)).decode().replace("\n", "")
lines = [out[k:k + 64] for k in range(0, len(out), 64)]
open(sys.argv[2], "w").write("-----BEGIN CERTIFICATE-----\n" + "\n".join(lines) + "\n-----END CERTIFICATE-----\n")
print(f"changed byte {i + len('server.tes')} of {len(der)}: server.test -> server.tesu")
