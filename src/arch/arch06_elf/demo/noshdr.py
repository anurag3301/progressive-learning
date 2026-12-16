# noshdr.py: copy an ELF file and wipe its section header table from the ELF header
# (e_shoff, e_shnum, e_shstrndx = 0). The loader only needs the program headers.
import os
import struct
import sys

src, dst = sys.argv[1], sys.argv[2]
data = bytearray(open(src, "rb").read())
struct.pack_into("<Q", data, 0x28, 0)     # e_shoff
struct.pack_into("<H", data, 0x3C, 0)     # e_shnum
struct.pack_into("<H", data, 0x3E, 0)     # e_shstrndx
open(dst, "wb").write(data)
os.chmod(dst, 0o755)
print(f"{dst}: same {len(data)} bytes, section header table removed from the header")
