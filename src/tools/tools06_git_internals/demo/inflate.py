# inflate.py: print a loose git object as stored on disk (zlib-inflated, raw bytes).
import sys
import zlib

raw = open(sys.argv[1], "rb").read()
data = zlib.decompress(raw)
print(len(raw), "bytes on disk, starts with", raw[:2].hex())
print(data)
