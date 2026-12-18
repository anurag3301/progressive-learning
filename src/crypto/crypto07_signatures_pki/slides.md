<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```ini ext.cnf    source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
Keys and dates are new on every run; some verifications fail on purpose.
-->

---

## What you need

Only the **openssl** command line tool (and Python 3 for `tamper.py`). These outputs are from a small VPS running Ubuntu 24.04:

```sh
openssl version
```

```output
$ openssl version
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)

--- 1. Ed25519: sign and verify
```

Keys, signatures and dates are random or time-based, so your hex values and dates will differ.

---

## Ed25519: a key pair

A private key, its public key as PEM, and the public key's size in DER form.

```sh
openssl genpkey -algorithm ed25519 -out alice.key
openssl pkey -in alice.key -pubout -out alice.pub
cat alice.pub
openssl pkey -in alice.pub -pubin -outform DER | wc -c
```

```output
$ cat alice.pub
-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAYsCzXZTjChNmSNVIZzQXfDr6CWoMF2iUNQEutwDdpdU=
-----END PUBLIC KEY-----

$ openssl pkey -in alice.pub -pubin -outform DER | wc -c
44
```

- 44 bytes = a 12-byte header naming the algorithm + the 32-byte public key.

---

## Sign and verify

`-rawin`: Ed25519 hashes the whole message itself (RFC 8032), so it takes the raw message, not a digest.

```sh
echo 'pay bob 10 euros' > msg.txt
openssl pkeyutl -sign -inkey alice.key -rawin -in msg.txt -out msg.sig
wc -c < msg.sig; od -An -tx1 msg.sig | head -2
openssl pkeyutl -verify -pubin -inkey alice.pub -rawin -in msg.txt -sigfile msg.sig
```

```output
$ wc -c < msg.sig; od -An -tx1 msg.sig | head -2
64
 5f 0f 51 f5 6d a7 30 37 ea 61 6b 2e 44 f6 06 3a
 c3 a7 1a 7a e0 b8 c9 34 66 69 8c 0c b5 2a 14 7a

$ openssl pkeyutl -verify -pubin -inkey alice.pub -rawin -in msg.txt -sigfile msg.sig
Signature Verified Successfully
```

- A signature is 64 bytes.

---

## Tamper, then sign twice

Change the message: the old signature no longer verifies. Sign the original again: byte-for-byte the same signature.

```sh
echo 'pay bob 99 euros' > msg.txt
openssl pkeyutl -verify -pubin -inkey alice.pub -rawin -in msg.txt -sigfile msg.sig
echo 'pay bob 10 euros' > msg.txt
openssl pkeyutl -sign -inkey alice.key -rawin -in msg.txt | cmp - msg.sig && echo same signature twice
```

```output
$ openssl pkeyutl -sign -inkey alice.key -rawin -in msg.txt | cmp - msg.sig && echo same signature twice
same signature twice

--- 2. a tiny CA: root, intermediate, leaf
```

- The failed verify prints `Signature Verification Failure` (second verify in demo/out.txt).
- Ed25519 is deterministic: the nonce comes from the key and the message, not from a random number generator.

---

## ext.cnf: the policy for each kind of certificate

One section per certificate type; `[req]` only exists so `openssl req -config` accepts the file.

```ini ext.cnf
# X.509 v3 extensions for the tiny CA in run.sh (openssl req -config / x509 -extfile)

[req]
distinguished_name = dn
[dn]

[v3_root]
basicConstraints = critical, CA:TRUE
keyUsage = critical, keyCertSign, cRLSign
subjectKeyIdentifier = hash

[v3_inter]
basicConstraints = critical, CA:TRUE, pathlen:0
keyUsage = critical, keyCertSign, cRLSign
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid

[v3_leaf]
basicConstraints = critical, CA:FALSE
keyUsage = critical, digitalSignature
extendedKeyUsage = serverAuth
subjectAltName = DNS:server.test
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid
```

- `basicConstraints`: CA or not; `pathlen:0` = may sign servers, not more CAs.
- `keyUsage`: CAs get `keyCertSign`; the server only `digitalSignature`.
- `subjectAltName`: where clients look for the host name.

---

## Build the tiny CA

Root (self-signed, 10 years), intermediate (signed by the root, 5 years), server (signed by the intermediate, 90 days).

```sh
openssl genpkey -algorithm ed25519 -out root.key
openssl req -x509 -new -key root.key -subj '/CN=Tiny Root CA' -days 3650 -set_serial 1 -config ext.cnf -extensions v3_root -out root.crt
openssl genpkey -algorithm ed25519 -out inter.key
openssl req -new -key inter.key -subj '/CN=Tiny Intermediate CA' -out inter.csr
openssl x509 -req -in inter.csr -CA root.crt -CAkey root.key -set_serial 4097 -days 1825 -extfile ext.cnf -extensions v3_inter -out inter.crt
openssl genpkey -algorithm ed25519 -out leaf.key
openssl req -new -key leaf.key -subj '/CN=server.test' -out leaf.csr
openssl x509 -req -in leaf.csr -CA inter.crt -CAkey inter.key -set_serial 8193 -days 90 -extfile ext.cnf -extensions v3_leaf -out leaf.crt
```

```output
$ openssl x509 -req -in inter.csr -CA root.crt -CAkey root.key -set_serial 4097 -days 1825 -extfile ext.cnf -extensions v3_inter -out inter.crt
Certificate request self-signature ok
subject=CN = Tiny Intermediate CA

$ openssl x509 -req -in leaf.csr -CA inter.crt -CAkey inter.key -set_serial 8193 -days 90 -extfile ext.cnf -extensions v3_leaf -out leaf.crt
Certificate request self-signature ok
subject=CN = server.test
```

- `Certificate request self-signature ok`: the CSR is signed with the requester's own key, proving they hold it.

---

## Read the server certificate

The hex dumps of the key and signature are filtered out with grep.

```sh
openssl x509 -in leaf.crt -noout -text | grep -v -E '^ +[0-9a-f]{2}:'
```

```output
$ openssl x509 -in leaf.crt -noout -text | grep -v -E '^ +[0-9a-f]{2}:'
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number: 8193 (0x2001)
        Signature Algorithm: ED25519
        Issuer: CN = Tiny Intermediate CA
        Validity
            Not Before: Dec 18 23:05:32 2026 GMT
            Not After : Mar 18 23:05:32 2027 GMT
        Subject: CN = server.test
        Subject Public Key Info:
            Public Key Algorithm: ED25519
                ED25519 Public-Key:
                pub:
        X509v3 extensions:
            X509v3 Basic Constraints: critical
                CA:FALSE
            X509v3 Key Usage: critical
                Digital Signature
            X509v3 Extended Key Usage: 
                TLS Web Server Authentication
            X509v3 Subject Alternative Name: 
                DNS:server.test
            X509v3 Subject Key Identifier: 
                8E:0B:FD:AC:4A:46:BE:BE:AC:86:72:AD:E7:FC:6D:4A:60:4A:02:76
            X509v3 Authority Key Identifier: 
    Signature Algorithm: ED25519
    Signature Value:
```

---

## The DER structure

Three parts: the to-be-signed certificate, the signature algorithm, the signature.

```sh
openssl asn1parse -in leaf.crt | head -4; openssl asn1parse -in leaf.crt | tail -3
```

```output
$ openssl asn1parse -in leaf.crt | head -4; openssl asn1parse -in leaf.crt | tail -3
    0:d=0  hl=4 l= 372 cons: SEQUENCE          
    4:d=1  hl=4 l= 294 cons: SEQUENCE          
    8:d=2  hl=2 l=   3 cons: cont [ 0 ]        
   10:d=3  hl=2 l=   1 prim: INTEGER           :02
  302:d=1  hl=2 l=   5 cons: SEQUENCE          
  304:d=2  hl=2 l=   3 prim: OBJECT            :ED25519
  309:d=1  hl=2 l=  65 prim: BIT STRING        

--- 3. verifying the chain
```

- Offset 4: the 294-byte TBSCertificate; `INTEGER :02` is version 3.
- The 65-byte BIT STRING = 1 byte of unused-bits count + the 64-byte Ed25519 signature.

---

## Verify the chain

Trust only the root (`-CAfile`); pass the intermediate as an untrusted helper.

```sh
openssl verify -CAfile root.crt -untrusted inter.crt leaf.crt
openssl verify -CAfile root.crt -untrusted inter.crt -show_chain leaf.crt
openssl verify -CAfile root.crt leaf.crt
```

```output
$ openssl verify -CAfile root.crt -untrusted inter.crt leaf.crt
leaf.crt: OK

$ openssl verify -CAfile root.crt -untrusted inter.crt -show_chain leaf.crt
leaf.crt: OK
Chain:
depth=0: CN = server.test (untrusted)
depth=1: CN = Tiny Intermediate CA (untrusted)
depth=2: CN = Tiny Root CA

$ openssl verify -CAfile root.crt leaf.crt
CN = server.test
error 20 at 0 depth lookup: unable to get local issuer certificate
error leaf.crt: verification failed
```

- Without the intermediate: error 20. A server that does not send its intermediate causes exactly this.

---

## Host name and time



```sh
openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname server.test leaf.crt
openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname bank.example leaf.crt
openssl verify -CAfile root.crt -untrusted inter.crt -attime $(date -d '+100 days' +%s) leaf.crt
```

```output
$ openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname server.test leaf.crt
leaf.crt: OK

$ openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname bank.example leaf.crt
CN = server.test
error 62 at 0 depth lookup: hostname mismatch
error leaf.crt: verification failed

$ openssl verify -CAfile root.crt -untrusted inter.crt -attime $(date -d '+100 days' +%s) leaf.crt
CN = server.test
error 10 at 0 depth lookup: certificate has expired
error leaf.crt: verification failed

--- 4. attacks that fail
```

- `-attime` pretends it is 100 days later: the 90-day certificate has expired.

---

## Attack 1: edit a certificate

Change one byte of the subject name and keep the old signature.

```python tamper.py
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
```

```sh
python3 tamper.py leaf.crt evil.crt
openssl verify -CAfile root.crt -untrusted inter.crt evil.crt
```

```output
$ python3 tamper.py leaf.crt evil.crt
changed byte 112 of 376: server.test -> server.tesu

$ openssl verify -CAfile root.crt -untrusted inter.crt evil.crt
CN = server.tesu
error 7 at 0 depth lookup: certificate signature failure
error evil.crt: verification failed
406742A6DF740000:error:06880006:asn1 encoding routines:ASN1_item_verify_ctx:EVP lib:../crypto/asn1/a_verify.c:217:
```

---

## Attack 2: a server certificate acting as a CA

Signing works (it is just math); verification refuses the result three times over.

```sh
openssl req -new -key leaf.key -subj '/CN=bank.example' -out bank.csr
openssl x509 -req -in bank.csr -CA leaf.crt -CAkey leaf.key -set_serial 666 -days 90 -extfile ext.cnf -extensions v3_leaf -out bank.crt
cat inter.crt leaf.crt > untrusted.pem && openssl verify -CAfile root.crt -untrusted untrusted.pem bank.crt
```

```output
$ cat inter.crt leaf.crt > untrusted.pem && openssl verify -CAfile root.crt -untrusted untrusted.pem bank.crt
CN = server.test
error 79 at 1 depth lookup: invalid CA certificate
CN = Tiny Intermediate CA
error 25 at 2 depth lookup: path length constraint exceeded
CN = server.test
error 32 at 1 depth lookup: key usage does not include certificate signing
error bank.crt: verification failed
```

- 79: `CA:FALSE`.  25: the intermediate's `pathlen:0`.  32: no `keyCertSign` in key usage.

---

## Attack 3: a fake root with the same name

Mallory's root is also called `Tiny Root CA`, but it is not the key in our trust store.

```sh
openssl genpkey -algorithm ed25519 -out mallory.key
openssl req -x509 -new -key mallory.key -subj '/CN=Tiny Root CA' -days 3650 -set_serial 1 -config ext.cnf -extensions v3_root -out fake_root.crt
openssl x509 -req -in leaf.csr -CA fake_root.crt -CAkey mallory.key -set_serial 7 -days 90 -extfile ext.cnf -extensions v3_leaf -out fake_leaf.crt
openssl verify -CAfile root.crt fake_leaf.crt
```

```output
$ openssl verify -CAfile root.crt fake_leaf.crt
CN = server.test
error 20 at 0 depth lookup: unable to get local issuer certificate
error fake_leaf.crt: verification failed

--- 5. the real trust store
```

- Most likely OpenSSL never tries the real root as issuer, because the authority key identifier does not match its key.

---

## The system trust store

How many root certificates this Ubuntu system trusts:

```sh
awk '/BEGIN CERT/' /etc/ssl/certs/ca-certificates.crt | wc -l
```

```output
$ awk '/BEGIN CERT/' /etc/ssl/certs/ca-certificates.crt | wc -l
146
```

---

## Cheat sheet



- Sign: `openssl pkeyutl -sign -inkey k.key -rawin -in msg -out msg.sig`; verify with `-verify -pubin -inkey k.pub -sigfile msg.sig`.
- Ed25519: 32-byte public key, 64-byte signature, deterministic.
- Self-signed root: `openssl req -x509 -new -key root.key -subj ... -extensions v3_root`.
- Sign a CSR: `openssl x509 -req -in x.csr -CA ca.crt -CAkey ca.key -extfile ext.cnf -extensions ...`.
- Verify: `openssl verify -CAfile root.crt -untrusted inter.crt [-verify_hostname H] leaf.crt`.
- Errors seen: 20 no issuer, 62 hostname mismatch, 10 expired, 7 signature failure, 79 invalid CA, 25 path length, 32 key usage.
- Mistakes: no intermediate sent, no host-name check, verification turned off.

Next: **crypto08_tls13**, the TLS 1.3 handshake.
