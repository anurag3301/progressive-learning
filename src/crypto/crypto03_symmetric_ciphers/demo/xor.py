"""Byte tools for the malleability and nonce-reuse demos (std only).
  python3 xor.py flip FILE OFFSET MASKHEX   XOR one byte of FILE in place
  python3 xor.py xor A B [C]                print A ^ B (^ C) as text, shortest length"""
import sys

if sys.argv[1] == "flip":
    path, off, mask = sys.argv[2], int(sys.argv[3]), int(sys.argv[4], 16)
    d = bytearray(open(path, "rb").read())
    d[off] ^= mask
    open(path, "wb").write(d)
elif sys.argv[1] == "xor":
    parts = [open(p, "rb").read() for p in sys.argv[2:]]
    n = min(len(p) for p in parts)
    out = bytearray(n)
    for p in parts:
        for i in range(n):
            out[i] ^= p[i]
    sys.stdout.write(out.decode("latin-1").replace("\x00", "."))
    sys.stdout.write("\n" if not out.endswith(b"\n") else "")
