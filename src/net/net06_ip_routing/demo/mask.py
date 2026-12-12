"""Mask this VPS's public addresses before they reach the video: reads stdin, writes
stdout. Public IPv4 a.b.c.d -> 10.20.c.d (prefix lengths stay valid), MACs ->
02:00:00:00:xx:yy, global IPv6 -> 2001:db8:..., link-local IPv6 -> fe80::masked.
Loopback, 0.0.0.0, 1.1.1.1 and documentation addresses (192.0.2.x) are kept."""
import re
import sys

KEEP = ("127.", "0.", "1.1.1.1", "192.0.2.", "255.")


def v4(m):
    s = m.group(0)
    if s.startswith(KEEP):
        return s
    a, b, c, d = s.split(".")
    return f"10.20.{c}.{d}"


def mac(m):
    p = m.group(0).split(":")
    if p == ["00"] * 6 or p == ["ff"] * 6:
        return m.group(0)
    return "02:00:00:00:" + ":".join(p[4:])


for line in sys.stdin:
    line = re.sub(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b", mac, line)
    line = re.sub(r"\bfe80::[0-9a-f:]+", "fe80::masked", line)
    line = re.sub(r"\b2[0-9a-f]{3}:[0-9a-f]{1,4}:", "2001:db8:", line)
    line = re.sub(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", v4, line)
    sys.stdout.write(line)
