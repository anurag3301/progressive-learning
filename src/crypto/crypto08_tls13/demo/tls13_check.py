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
