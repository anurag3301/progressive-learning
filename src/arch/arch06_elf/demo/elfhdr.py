# elfhdr.py: read an ELF64 little-endian file by hand, with nothing but struct.
# Prints the file header, the program headers (segments) and the section headers.
import struct
import sys

data = open(sys.argv[1], "rb").read()
assert data[:4] == b"\x7fELF", "not an ELF file"
assert data[4] == 2 and data[5] == 1, "only ELF64 little-endian here"

# Elf64_Ehdr: 16-byte e_ident, then 13 fields, 64 bytes in total
(e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize,
 e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from("<HHIQQQIHHHHHH", data, 16)
TYPES = {1: "REL (relocatable)", 2: "EXEC", 3: "DYN (shared object or PIE)", 4: "CORE"}
print(f"magic {data[:4]}, class ELF64, little-endian, header {e_ehsize} bytes")
print(f"type {TYPES.get(e_type, e_type)}, machine {e_machine} (62 = x86-64), entry {e_entry:#x}")
print(f"{e_phnum} program headers at offset {e_phoff}, {e_shnum} section headers at offset {e_shoff}")

PT = {0: "NULL", 1: "LOAD", 2: "DYNAMIC", 3: "INTERP", 4: "NOTE", 6: "PHDR", 7: "TLS",
      0x6474E550: "GNU_EH_FRAME", 0x6474E551: "GNU_STACK", 0x6474E552: "GNU_RELRO",
      0x6474E553: "GNU_PROPERTY"}
print("segments (what the loader maps):")
for i in range(e_phnum):
    p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = \
        struct.unpack_from("<IIQQQQQQ", data, e_phoff + i * e_phentsize)
    rwx = "".join(c if p_flags & b else "-" for c, b in (("r", 4), ("w", 2), ("x", 1)))
    print(f"  {PT.get(p_type, hex(p_type)):13} {rwx} offset {p_offset:#7x} vaddr {p_vaddr:#7x}"
          f" filesz {p_filesz:#7x} memsz {p_memsz:#7x}")

if e_shnum == 0:
    print("no section headers")
    sys.exit(0)
SH = "<IIQQQQIIQQ"                     # Elf64_Shdr, 64 bytes
shdrs = [struct.unpack_from(SH, data, e_shoff + i * e_shentsize) for i in range(e_shnum)]
strtab = shdrs[e_shstrndx]
names = data[strtab[4]:strtab[4] + strtab[5]]


def name(off):
    return names[off:names.index(b"\0", off)].decode()


print("sections (what the linker and debugger use), first ones:")
for sh in shdrs[1:9]:
    sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size = sh[:6]
    print(f"  {name(sh_name):20} addr {sh_addr:#7x} offset {sh_offset:#7x} size {sh_size:#6x}")
