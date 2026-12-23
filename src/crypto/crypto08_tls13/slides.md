<!--
Slides for the course page: commands you can copy and run, with their real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```python file.py  source file (the word after the language is its path relative to demo/)
  ```sh              commands to type
  ```output          what they printed (real, from demo/out.txt)
Everything talks to a local openssl s_server on 127.0.0.1.
-->

---

## What you need

**OpenSSL** (the `openssl` command line tool) and **Python 3** (standard library only). These outputs are from a small VPS (2 vCPU Xeon E5-2680 v4, Ubuntu 24.04):

```sh
openssl version
```

```output
$ openssl version
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
```

Run the commands from `demo/`. `run.sh` runs all of them in order, starts and stops the servers, and deletes the keys and traces at the end.

---

## A certificate for localhost

A self-signed Ed25519 certificate (the CA from crypto07 would work too).

```sh
openssl req -x509 -newkey ed25519 -nodes -keyout key.pem -out cert.pem -days 1 -subj /CN=localhost 2>/dev/null
openssl x509 -in cert.pem -noout -subject -issuer
```

```output
$ openssl req -x509 -newkey ed25519 -nodes -keyout key.pem -out cert.pem -days 1 -subj /CN=localhost 2>/dev/null

$ openssl x509 -in cert.pem -noout -subject -issuer
subject=CN = localhost
issuer=CN = localhost
```

- Self-signed: subject and issuer are the same, so the client must be told to trust it (`-CAfile`).

---

## A server and a traced client

```sh
openssl s_server -accept 4433 -cert cert.pem -key key.pem -www -naccept 4 &
openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_3 -ciphersuites TLS_AES_128_GCM_SHA256 -trace -msgfile trace13.txt < /dev/null 2>&1 | grep -E '^New,|Peer signature|Server Temp Key|Verification:|has read'
```

```output
$ openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_3 -ciphersuites TLS_AES_128_GCM_SHA256 -trace -msgfile trace13.txt < /dev/null 2>&1 | grep -E '^New,|Peer signature|Server Temp Key|Verification:|has read'
Peer signature type: Ed25519
Server Temp Key: X25519, 253 bits
SSL handshake has read 668 bytes and written 303 bytes
Verification: OK
New, TLSv1.3, Cipher is TLS_AES_128_GCM_SHA256
```

- `-www` makes the server answer HTTP requests; `-naccept 4` exits after four connections.
- `-tls1_3 -ciphersuites TLS_AES_128_GCM_SHA256` pins the version and suite (SHA-256 keeps the numbers simple).
- `-trace -msgfile` writes every decoded message to a file.
- The whole handshake: 668 bytes read, 303 written.

---

## The trace: ClientHello and ServerHello

```sh
grep -E '^(Sent|Received) Record|Content Type|^    [A-Za-z]+, Length=|_version=|session_id|cipher_suite|\{0x13|extension_type=(server_name|supported_versions|signature_algorithms|key_share|psk_key)|ed25519 \(|TLS 1.3 \(772\)|NamedGroup|key_exchange:|psk_dhe_ke' trace13.txt
```

```output
$ grep -E '^(Sent|Received) Record|Content Type|^    [A-Za-z]+, Length=|_version=|session_id|cipher_suite|\{0x13|extension_type=(server_name|supported_versions|signature_algorithms|key_share|psk_key)|ed25519 \(|TLS 1.3 \(772\)|NamedGroup|key_exchange:|psk_dhe_ke' trace13.txt
Sent Record
  Content Type = Handshake (22)
    ClientHello, Length=230
      client_version=0x303 (TLS 1.2)
      session_id (len=32): DA0DD4D41A32ED154474B194E1CFC12DAEDD2B2A75718492BD8503CC62292F21
      cipher_suites (len=4)
        {0x13, 0x01} TLS_AES_128_GCM_SHA256
        extension_type=server_name(0), length=14
        extension_type=signature_algorithms(13), length=30
          ed25519 (0x0807)
        extension_type=supported_versions(43), length=3
          TLS 1.3 (772)
        extension_type=psk_key_exchange_modes(45), length=2
          psk_dhe_ke (1)
        extension_type=key_share(51), length=38
            NamedGroup: ecdh_x25519 (29)
            key_exchange:  (len=32): 8D23730FD3B5A2940D6EE19C7D1D5860823E5A40C2EEA91D703C07F78BEF9F13
Received Record
  Content Type = Handshake (22)
    ServerHello, Length=118
      server_version=0x303 (TLS 1.2)
      session_id (len=32): DA0DD4D41A32ED154474B194E1CFC12DAEDD2B2A75718492BD8503CC62292F21
      cipher_suite {0x13, 0x01} TLS_AES_128_GCM_SHA256
        extension_type=supported_versions(43), length=2
            TLS 1.3 (772)
        extension_type=key_share(51), length=36
            NamedGroup: ecdh_x25519 (29)
            key_exchange:  (len=32): 1F36260D69941EC1A5622690AE3ECF5567D16F94DB5F9A0D414A23D55D7F1765
```

(trimmed: the first lines of the same output; the rest is on the next slide)

- The real version is in `supported_versions` (772 = TLS 1.3); `client_version` still says TLS 1.2 for middleboxes.
- Both hellos carry a fresh 32-byte X25519 `key_share`: after the ServerHello both sides can compute the shared secret.
- The ServerHello echoes the 32-byte `session_id`: middlebox compatibility mode (RFC 8446, appendix D.4).

---

## The trace: the encrypted flight

The rest of the same output:

```output
Received Record
  Content Type = ChangeCipherSpec (20)
Received Record
  Content Type = ApplicationData (23)
  Inner Content Type = Handshake (22)
    EncryptedExtensions, Length=2
Received Record
  Content Type = ApplicationData (23)
  Inner Content Type = Handshake (22)
    Certificate, Length=329
Received Record
  Content Type = ApplicationData (23)
  Inner Content Type = Handshake (22)
    CertificateVerify, Length=68
      Signature Algorithm: ed25519 (0x0807)
Received Record
  Content Type = ApplicationData (23)
  Inner Content Type = Handshake (22)
    Finished, Length=32
Sent Record
  Content Type = ChangeCipherSpec (20)
Sent Record
  Content Type = ApplicationData (23)
  Inner Content Type = Handshake (22)
    Finished, Length=32
Sent Record
  Content Type = ApplicationData (23)
  Inner Content Type = Alert (21)
```

- Outer content type 23 (application data) for every encrypted record; the real type is inside (`Inner Content Type`).
- The certificate is encrypted in TLS 1.3.
- `CertificateVerify` signs the transcript hash with the certificate's Ed25519 key; `Finished` is an HMAC over the transcript.
- The one-byte `ChangeCipherSpec` records are only there for old middleboxes.

---

## A key log

A second connection, sending a real HTTP request, with `-msg` (plaintext handshake bytes) and `-keylogfile`.

```sh
printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_3 -ciphersuites TLS_AES_128_GCM_SHA256 -msg -msgfile msg1.txt -keylogfile keys1.txt -ign_eof 2>&1 | grep -E '^HTTP/'
cut -c1-100 keys1.txt
```

```output
$ printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_3 -ciphersuites TLS_AES_128_GCM_SHA256 -msg -msgfile msg1.txt -keylogfile keys1.txt -ign_eof 2>&1 | grep -E '^HTTP/'
HTTP/1.0 200 ok

$ cut -c1-100 keys1.txt
# SSL/TLS secrets log file, generated by OpenSSL
SERVER_HANDSHAKE_TRAFFIC_SECRET c99ed527d7840f28be3c482f5d4e55f9aec49616a862c0f3cd65c7172dc79623 2b4
EXPORTER_SECRET c99ed527d7840f28be3c482f5d4e55f9aec49616a862c0f3cd65c7172dc79623 2e4d8b5d4b2cad2039b
SERVER_TRAFFIC_SECRET_0 c99ed527d7840f28be3c482f5d4e55f9aec49616a862c0f3cd65c7172dc79623 da440dcd11b
CLIENT_HANDSHAKE_TRAFFIC_SECRET c99ed527d7840f28be3c482f5d4e55f9aec49616a862c0f3cd65c7172dc79623 ac2
CLIENT_TRAFFIC_SECRET_0 c99ed527d7840f28be3c482f5d4e55f9aec49616a862c0f3cd65c7172dc79623 44e641957a9
```

- Each line: label, client random (identifies the connection), secret. `cut` only shortens them for display.
- Wireshark can use this file to decrypt a capture. Treat it like a private key.

---

## tls13_check.py: recompute the Finished MACs

```python tls13_check.py
"""tls13_check.py: re-derive TLS 1.3 values from a real handshake, with only the
standard library. Input: an `openssl s_client -msg` dump and its -keylogfile.
RFC 8446: HKDF-Expand-Label (7.1), traffic keys (7.3), Finished (4.4.4).
Assumes TLS_AES_128_GCM_SHA256 (SHA-256, 16-byte key, 12-byte IV)."""
import hashlib
import hmac
import re
import sys


def hkdf_expand(secret, info, length):
    out, t, i = b"", b"", 1
    while len(out) < length:
        t = hmac.new(secret, t + info + bytes([i]), hashlib.sha256).digest()
        out += t
        i += 1
    return out[:length]


def expand_label(secret, label, context, length):
    full = b"tls13 " + label
    info = (length.to_bytes(2, "big") + bytes([len(full)]) + full
            + bytes([len(context)]) + context)
    return hkdf_expand(secret, info, length)


def handshake_messages(path):
    """[(direction, name, bytes)] for every handshake message in a -msg dump."""
    msgs, cur = [], None
    for line in open(path):
        m = re.match(r"(>>>|<<<) TLS 1\.3, Handshake \[length \w+\], (\w+)", line)
        if m:
            cur = [m.group(1), m.group(2), bytearray()]
            msgs.append(cur)
        elif line.startswith((">>>", "<<<")):
            cur = None
        elif cur is not None:
            cur[2] += bytes.fromhex(line.strip())
    return [(d, n, bytes(b)) for d, n, b in msgs]


def key_share(msg, in_client_hello):
    """The x25519 public key from the key_share extension (type 51)."""
    p = 4 + 2 + 32                           # header, version, random
    p += 1 + msg[p]                          # session id
    if in_client_hello:
        p += 2 + int.from_bytes(msg[p:p + 2], "big")   # cipher suites
        p += 1 + msg[p]                                # compression
    else:
        p += 2 + 1                                     # suite, compression
    end = p + 2 + int.from_bytes(msg[p:p + 2], "big")
    p += 2
    while p < end:
        typ, ln = int.from_bytes(msg[p:p + 2], "big"), int.from_bytes(msg[p + 2:p + 4], "big")
        body = msg[p + 4:p + 4 + ln]
        if typ == 51:
            q = 2 if in_client_hello else 0           # client: list length first
            return body[q + 4:q + 4 + int.from_bytes(body[q + 2:q + 4], "big")]
        p += 4 + ln
    return None


def main(msgfile, keyfile):
    msgs = handshake_messages(msgfile)
    keys = {}
    for line in open(keyfile):
        if not line.startswith("#"):
            label, crandom, secret = line.split()
            keys[label] = (crandom, bytes.fromhex(secret))
    for d, n, b in msgs:
        print(f"{'client' if d == '>>>' else 'server'} -> {n:<20} {len(b):4} bytes")
    ch, sh = msgs[0][2], msgs[1][2]
    print("client random (ClientHello):", ch[6:38].hex()[:32] + "...")
    print("client random (keylog):     ", keys["CLIENT_HANDSHAKE_TRAFFIC_SECRET"][0][:32] + "...")
    print("client x25519 share:", key_share(ch, True).hex()[:32] + "...")
    print("server x25519 share:", key_share(sh, False).hex()[:32] + "...")

    s_hs = keys["SERVER_HANDSHAKE_TRAFFIC_SECRET"][1]
    c_hs = keys["CLIENT_HANDSHAKE_TRAFFIC_SECRET"][1]
    print("server handshake key:", expand_label(s_hs, b"key", b"", 16).hex())
    print("server handshake iv: ", expand_label(s_hs, b"iv", b"", 12).hex())

    names = [n for _, n, _ in msgs]
    sfin = names.index("Finished")           # the server's Finished comes first
    for who, secret, idx in (("server", s_hs, sfin), ("client", c_hs, sfin + 1)):
        transcript = b"".join(b for _, _, b in msgs[:idx])
        fkey = expand_label(secret, b"finished", b"", 32)
        want = hmac.new(fkey, hashlib.sha256(transcript).digest(), hashlib.sha256).digest()
        got = msgs[idx][2][4:]
        print(f"{who} Finished: computed {want.hex()[:24]}... "
              f"sent {got.hex()[:24]}... {'MATCH' if want == got else 'DIFFERENT'}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

```sh
python3 tls13_check.py msg1.txt keys1.txt
```

```output
$ python3 tls13_check.py msg1.txt keys1.txt
client -> ClientHello           234 bytes
server -> ServerHello           122 bytes
server -> EncryptedExtensions     6 bytes
server -> Certificate           333 bytes
server -> CertificateVerify      72 bytes
server -> Finished               36 bytes
client -> Finished               36 bytes
server -> NewSessionTicket      217 bytes
server -> NewSessionTicket      217 bytes
client random (ClientHello): c99ed527d7840f28be3c482f5d4e55f9...
client random (keylog):      c99ed527d7840f28be3c482f5d4e55f9...
client x25519 share: 7ee031266490c40dc17647e9d06b3f36...
server x25519 share: 85b308d6f95a5b47fa651bf887f748e1...
server handshake key: dac6146e943f08991ea51e104c4f5f8b
server handshake iv:  eee12449f982fdff8fd2d4c5
server Finished: computed f0fd68926ab7d7461fdc3ee9... sent f0fd68926ab7d7461fdc3ee9... MATCH
client Finished: computed b7d00a5be8049b438f5ad383... sent b7d00a5be8049b438f5ad383... MATCH
```

- `expand_label` is HKDF-Expand-Label from RFC 8446 section 7.1; `hkdf_expand` is HKDF-Expand from RFC 5869.
- `finished_key = Expand-Label(handshake traffic secret, "finished", "", 32)`, then `HMAC(finished_key, SHA-256(transcript))`.
- Both computed values MATCH what OpenSSL sent: the reading of the key schedule is right.
- Two `NewSessionTicket` messages follow the handshake (for resumption).

---

## Forward secrecy: a third connection

```sh
printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_3 -ciphersuites TLS_AES_128_GCM_SHA256 -msg -msgfile msg2.txt -keylogfile keys2.txt -ign_eof 2>&1 | grep -E '^HTTP/'
python3 tls13_check.py msg2.txt keys2.txt | grep -E 'share|Finished'
```

```output
$ printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_3 -ciphersuites TLS_AES_128_GCM_SHA256 -msg -msgfile msg2.txt -keylogfile keys2.txt -ign_eof 2>&1 | grep -E '^HTTP/'
HTTP/1.0 200 ok

$ python3 tls13_check.py msg2.txt keys2.txt | grep -E 'share|Finished'
server -> Finished               36 bytes
client -> Finished               36 bytes
client x25519 share: 2e8499fa392e7db0f0237c87ea48b352...
server x25519 share: bf4ac9aaf9a490ec39ec261b070f81c9...
server Finished: computed e645bb6bf37729a87116acf2... sent e645bb6bf37729a87116acf2... MATCH
client Finished: computed 5252d20c44acfb6717b2ecce... sent 5252d20c44acfb6717b2ecce... MATCH
```

- Same server, same certificate, but new key shares and new Finished values: every secret is fresh.
- The certificate key only signs; stealing `key.pem` later does not decrypt recorded sessions.

---

## The same server with TLS 1.2

```sh
openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_2 -trace -msgfile trace12.txt < /dev/null 2>&1 | grep -E '^New,|Server Temp Key'
grep -E '^(Sent|Received) Record|Content Type|^    [A-Za-z]+, Length=' trace12.txt
```

```output
$ openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_2 -trace -msgfile trace12.txt < /dev/null 2>&1 | grep -E '^New,|Server Temp Key'
Server Temp Key: X25519, 253 bits
New, TLSv1.2, Cipher is ECDHE-ECDSA-AES256-GCM-SHA384

$ grep -E '^(Sent|Received) Record|Content Type|^    [A-Za-z]+, Length=' trace12.txt
Sent Record
  Content Type = Handshake (22)
    ClientHello, Length=197
Received Record
  Content Type = Handshake (22)
    ServerHello, Length=61
Received Record
  Content Type = Handshake (22)
    Certificate, Length=326
Received Record
  Content Type = Handshake (22)
    ServerKeyExchange, Length=104
Received Record
  Content Type = Handshake (22)
    ServerHelloDone, Length=0
Sent Record
  Content Type = Handshake (22)
    ClientKeyExchange, Length=33
Sent Record
  Content Type = ChangeCipherSpec (20)
Sent Record
  Content Type = Handshake (22)
    Finished, Length=12
Received Record
  Content Type = Handshake (22)
    NewSessionTicket, Length=182
Received Record
  Content Type = ChangeCipherSpec (20)
Received Record
  Content Type = Handshake (22)
    Finished, Length=12
Sent Record
  Content Type = Alert (21)
```

- The suite name now includes key exchange and signature (Ed25519 runs under the ECDSA name).
- Every handshake record is content type 22: the certificate travels in clear text.
- Two round trips: the client can only send its key (`ClientKeyExchange`) after the server's whole first flight.

---

## A wrong guess: HelloRetryRequest

A second server that only accepts P-256; the client lists X25519 first.

```sh
openssl s_server -accept 4434 -cert cert.pem -key key.pem -www -groups P-256 -naccept 1 &
openssl s_client -connect 127.0.0.1:4434 -servername localhost -CAfile cert.pem -tls1_3 -groups X25519:P-256 -trace -msgfile trace_hrr.txt < /dev/null 2>&1 | grep -E '^New,|Server Temp Key'
grep -E '^    [A-Za-z]+, Length=|key_share|NamedGroup' trace_hrr.txt
```

```output
$ openssl s_client -connect 127.0.0.1:4434 -servername localhost -CAfile cert.pem -tls1_3 -groups X25519:P-256 -trace -msgfile trace_hrr.txt < /dev/null 2>&1 | grep -E '^New,|Server Temp Key'
Server Temp Key: ECDH, prime256v1, 256 bits
New, TLSv1.3, Cipher is TLS_AES_256_GCM_SHA384

$ grep -E '^    [A-Za-z]+, Length=|key_share|NamedGroup' trace_hrr.txt
    ClientHello, Length=218
        extension_type=key_share(51), length=38
            NamedGroup: ecdh_x25519 (29)
    ServerHello, Length=84
        extension_type=key_share(51), length=2
            NamedGroup: secp256r1 (P-256) (23)
    ClientHello, Length=251
        extension_type=key_share(51), length=71
            NamedGroup: secp256r1 (P-256) (23)
    ServerHello, Length=151
        extension_type=key_share(51), length=69
            NamedGroup: secp256r1 (P-256) (23)
    EncryptedExtensions, Length=2
    Certificate, Length=329
    CertificateVerify, Length=68
    Finished, Length=48
    Finished, Length=48
```

- The first `ServerHello` (84 bytes, a `key_share` of only 2 bytes naming P-256) is a HelloRetryRequest.
- The client sends a second `ClientHello` with a P-256 share: one extra round trip.

---

## Cheat sheet

- TLS 1.3 full handshake: 1 round trip; ClientHello and ServerHello each carry a key share.
- After the ServerHello everything is encrypted, including the certificate.
- `CertificateVerify`: signature over the transcript hash. `Finished`: HMAC over the transcript.
- Key schedule: early secret -> handshake secret (ECDHE) -> master secret, all with HKDF.
- Record keys: `Expand-Label(secret, "key")` and `"iv"`; nonce = iv XOR record number.
- Fresh ephemeral keys every handshake: forward secrecy.
- `openssl s_client -trace` decodes a handshake; `-keylogfile` exports the secrets.
- A wrong key share guess costs a HelloRetryRequest round trip.

Next: **crypto09_password_hashing**, password hashing.
