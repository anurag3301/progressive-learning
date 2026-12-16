<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

A Linux x86-64 machine with `gcc`, binutils (`readelf`, `objdump`, `nm`, `size`, `strip`) and `python3`. These outputs come from a small VPS: Ubuntu 24.04, **gcc 13.3**, **binutils 2.42**, glibc 2.39.

```sh
gcc --version | head -1
readelf --version | head -1
```

```output
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
GNU readelf (GNU Binutils for Ubuntu) 2.42
```

Run-time addresses change on every run (ASLR); offsets inside the file do not.

---

## The program: two translation units

```c prog.c
// prog.c: a small program whose ELF file we take apart.
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int add(int a, int b);            // defined in util.c: the linker must patch the call
extern int calls;                 // also defined in util.c

int counter = 42;                 // initialized data   -> .data
static char scratch[4096];        // zero-initialized   -> .bss (no bytes in the file)
const char greeting[] = "hello, ELF";   // read-only data -> .rodata

static void show_maps(void) {     // where did the kernel map our file?
    char exe[256], line[512];
    ssize_t n = readlink("/proc/self/exe", exe, sizeof exe - 1);
    exe[n > 0 ? n : 0] = '\0';
    const char *base = strrchr(exe, '/') ? strrchr(exe, '/') + 1 : exe;
    FILE *f = fopen("/proc/self/maps", "r");
    while (fgets(line, sizeof line, f)) {
        char range[64], perms[8], off[16], path[256] = "";
        sscanf(line, "%63s %7s %15s %*s %*s %255s", range, perms, off, path);
        if (strcmp(path, exe) == 0)          // our own mappings; print the file name only
            printf("  %s %s offset %s  %s\n", range, perms, off, base);
    }
    fclose(f);
}

int main(void) {
    scratch[0] = 1;
    counter = add(counter, 1);
    printf("%s: counter = %d, calls = %d\n", greeting, counter, calls);
    printf("main     %p  (.text)\n", (void *)main);
    printf("greeting %p  (.rodata)\n", (void *)greeting);
    printf("counter  %p  (.data)\n", (void *)&counter);
    printf("scratch  %p  (.bss)\n", (void *)scratch);
    printf("mappings of this file in /proc/self/maps:\n");
    show_maps();
    return 0;
}
```

```c util.c
// util.c: the second translation unit.
int calls;                        // zero-initialized -> .bss

int add(int a, int b) {
    calls++;
    return a + b;
}
```

---

## Build and run

```sh
gcc -O2 -Wall -c prog.c util.c
gcc prog.o util.o -o prog
./prog
file prog.o prog
```

```output
hello, ELF: counter = 43, calls = 1
main     0x56a2cd284180  (.text)
greeting 0x56a2cd285100  (.rodata)
counter  0x56a2cd287010  (.data)
scratch  0x56a2cd287040  (.bss)
mappings of this file in /proc/self/maps:
  56a2cd283000-56a2cd284000 r--p offset 00000000  prog
  56a2cd284000-56a2cd285000 r-xp offset 00001000  prog
  56a2cd285000-56a2cd286000 r--p offset 00002000  prog
  56a2cd286000-56a2cd287000 r--p offset 00002000  prog
  56a2cd287000-56a2cd288000 rw-p offset 00003000  prog
prog.o: ELF 64-bit LSB relocatable, x86-64, version 1 (SYSV), not stripped
prog:   ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, BuildID[sha1]=522f35856779b8a2f15bb05e2c2c8e93a442a782, for GNU/Linux 3.2.0, not stripped
```

- `main` minus its file offset (0x1180) gives the load base; every other address uses the same base.
- The maps lines are the LOAD segments, page by page; the second `r--p` at offset 0x2000 is the RELRO part of the writable segment.

---

## The ELF header: 64 bytes

```sh
od -A x -t x1 -N 64 prog
readelf -h prog
```

```output
000000 7f 45 4c 46 02 01 01 00 00 00 00 00 00 00 00 00
000010 03 00 3e 00 01 00 00 00 50 12 00 00 00 00 00 00
000020 40 00 00 00 00 00 00 00 18 39 00 00 00 00 00 00
000030 00 00 00 00 40 00 38 00 0d 00 40 00 1f 00 1e 00
000040
ELF Header:
  Magic:   7f 45 4c 46 02 01 01 00 00 00 00 00 00 00 00 00 
  Class:                             ELF64
  Data:                              2's complement, little endian
  Version:                           1 (current)
  OS/ABI:                            UNIX - System V
  ABI Version:                       0
  Type:                              DYN (Position-Independent Executable file)
  Machine:                           Advanced Micro Devices X86-64
  Version:                           0x1
  Entry point address:               0x1250
  Start of program headers:          64 (bytes into file)
  Start of section headers:          14616 (bytes into file)
  Flags:                             0x0
  Size of this header:               64 (bytes)
  Size of program headers:           56 (bytes)
  Number of program headers:         13
  Size of section headers:           64 (bytes)
  Number of section headers:         31
  Section header string table index: 30
```

- `7f 45 4c 46` is the magic; `02` = 64-bit, `01` = little-endian.
- The entry point bytes `50 12 00 ...` are little-endian: 0x1250.

---

## A parser in Python, from scratch

```python elfhdr.py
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
```

---

## The parser's output

```sh
python3 elfhdr.py prog
```

```output
magic b'\x7fELF', class ELF64, little-endian, header 64 bytes
type DYN (shared object or PIE), machine 62 (62 = x86-64), entry 0x1250
13 program headers at offset 64, 31 section headers at offset 14616
segments (what the loader maps):
  PHDR          r-- offset    0x40 vaddr    0x40 filesz   0x2d8 memsz   0x2d8
  INTERP        r-- offset   0x318 vaddr   0x318 filesz    0x1c memsz    0x1c
  LOAD          r-- offset     0x0 vaddr     0x0 filesz   0x890 memsz   0x890
  LOAD          r-x offset  0x1000 vaddr  0x1000 filesz   0x53d memsz   0x53d
  LOAD          r-- offset  0x2000 vaddr  0x2000 filesz   0x260 memsz   0x260
  LOAD          rw- offset  0x2d70 vaddr  0x3d70 filesz   0x2a4 memsz  0x12d8
  DYNAMIC       rw- offset  0x2d80 vaddr  0x3d80 filesz   0x1f0 memsz   0x1f0
  NOTE          r-- offset   0x338 vaddr   0x338 filesz    0x30 memsz    0x30
  NOTE          r-- offset   0x368 vaddr   0x368 filesz    0x44 memsz    0x44
  GNU_PROPERTY  r-- offset   0x338 vaddr   0x338 filesz    0x30 memsz    0x30
  GNU_EH_FRAME  r-- offset  0x210c vaddr  0x210c filesz    0x44 memsz    0x44
  GNU_STACK     rw- offset     0x0 vaddr     0x0 filesz     0x0 memsz     0x0
  GNU_RELRO     r-- offset  0x2d70 vaddr  0x3d70 filesz   0x290 memsz   0x290
sections (what the linker and debugger use), first ones:
  .interp              addr   0x318 offset   0x318 size   0x1c
  .note.gnu.property   addr   0x338 offset   0x338 size   0x30
  .note.gnu.build-id   addr   0x368 offset   0x368 size   0x24
  .note.ABI-tag        addr   0x38c offset   0x38c size   0x20
  .gnu.hash            addr   0x3b0 offset   0x3b0 size   0x24
  .dynsym              addr   0x3d8 offset   0x3d8 size  0x180
  .dynstr              addr   0x558 offset   0x558 size  0x106
  .gnu.version         addr   0x65e offset   0x65e size   0x20
```

- Same values as `readelf -h`: nothing but `struct.unpack_from` with the Elf64 layouts.
- The LOAD segment marked `rw-` has `memsz` larger than `filesz`: the rest is `.bss`.

---

## Sections of the object file

```sh
readelf -S -W prog.o
readelf -x .rodata prog.o
```

```output
There are 18 section headers, starting at offset 0xcf0:

Section Headers:
  [Nr] Name              Type            Address          Off    Size   ES Flg Lk Inf Al
  [ 0]                   NULL            0000000000000000 000000 000000 00      0   0  0
  [ 1] .text             PROGBITS        0000000000000000 000040 0001d2 00  AX  0   0 16
  [ 2] .rela.text        RELA            0000000000000000 0008b8 000150 18   I 15   1  8
  [ 3] .data             PROGBITS        0000000000000000 000214 000004 00  WA  0   0  4
  [ 4] .bss              NOBITS          0000000000000000 000220 001000 00  WA  0   0 32
  [ 5] .rodata.str1.1    PROGBITS        0000000000000000 000220 0000cb 01 AMS  0   0  1
  [ 6] .rodata.str1.8    PROGBITS        0000000000000000 0002f0 00002a 01 AMS  0   0  8
  [ 7] .text.startup     PROGBITS        0000000000000000 000320 0000c1 00  AX  0   0 16
  [ 8] .rela.text.startup RELA            0000000000000000 000a08 000210 18   I 15   7  8
  [ 9] .rodata           PROGBITS        0000000000000000 0003e8 00000b 00   A  0   0  8
  [10] .comment          PROGBITS        0000000000000000 0003f3 00002e 01  MS  0   0  1
  [11] .note.GNU-stack   PROGBITS        0000000000000000 000421 000000 00      0   0  1
  [12] .note.gnu.property NOTE            0000000000000000 000428 000020 00   A  0   0  8
  [13] .eh_frame         PROGBITS        0000000000000000 000448 000088 00   A  0   0  8
  [14] .rela.eh_frame    RELA            0000000000000000 000c18 000030 18   I 15  13  8
  [15] .symtab           SYMTAB          0000000000000000 0004d0 000318 18     16  18  8
  [16] .strtab           STRTAB          0000000000000000 0007e8 0000d0 00      0   0  1
  [17] .shstrtab         STRTAB          0000000000000000 000c48 0000a5 00      0   0  1
Key to Flags:
  W (write), A (alloc), X (execute), M (merge), S (strings), I (info),
  L (link order), O (extra OS processing required), G (group), T (TLS),
  C (compressed), x (unknown), o (OS specific), E (exclude),
  D (mbind), l (large), p (processor specific)

Hex dump of section '.rodata':
  0x00000000 68656c6c 6f2c2045 4c4600            hello, ELF.
```

- `.bss` is `NOBITS`: 0x1000 bytes in memory, none in the file. `.rodata` holds the 11 bytes of `hello, ELF`.
- GCC put `main` into `.text.startup`; the `.rela.*` sections are the linker's to-do list.

---

## Sections of the executable

```sh
readelf -S -W prog | grep -E '^ +\[|Nr'
```

```output
  [Nr] Name              Type            Address          Off    Size   ES Flg Lk Inf Al
  [ 0]                   NULL            0000000000000000 000000 000000 00      0   0  0
  [ 1] .interp           PROGBITS        0000000000000318 000318 00001c 00   A  0   0  1
  [ 2] .note.gnu.property NOTE            0000000000000338 000338 000030 00   A  0   0  8
  [ 3] .note.gnu.build-id NOTE            0000000000000368 000368 000024 00   A  0   0  4
  [ 4] .note.ABI-tag     NOTE            000000000000038c 00038c 000020 00   A  0   0  4
  [ 5] .gnu.hash         GNU_HASH        00000000000003b0 0003b0 000024 00   A  6   0  8
  [ 6] .dynsym           DYNSYM          00000000000003d8 0003d8 000180 18   A  7   1  8
  [ 7] .dynstr           STRTAB          0000000000000558 000558 000106 00   A  0   0  1
  [ 8] .gnu.version      VERSYM          000000000000065e 00065e 000020 02   A  6   0  2
  [ 9] .gnu.version_r    VERNEED         0000000000000680 000680 000060 00   A  7   1  8
  [10] .rela.dyn         RELA            00000000000006e0 0006e0 0000c0 18   A  6   0  8
  [11] .rela.plt         RELA            00000000000007a0 0007a0 0000f0 18  AI  6  24  8
  [12] .init             PROGBITS        0000000000001000 001000 00001b 00  AX  0   0  4
  [13] .plt              PROGBITS        0000000000001020 001020 0000b0 10  AX  0   0 16
  [14] .plt.got          PROGBITS        00000000000010d0 0010d0 000010 10  AX  0   0 16
  [15] .plt.sec          PROGBITS        00000000000010e0 0010e0 0000a0 10  AX  0   0 16
  [16] .text             PROGBITS        0000000000001180 001180 0003af 00  AX  0   0 16
  [17] .fini             PROGBITS        0000000000001530 001530 00000d 00  AX  0   0  4
  [18] .rodata           PROGBITS        0000000000002000 002000 00010b 00   A  0   0  8
  [19] .eh_frame_hdr     PROGBITS        000000000000210c 00210c 000044 00   A  0   0  4
  [20] .eh_frame         PROGBITS        0000000000002150 002150 000110 00   A  0   0  8
  [21] .init_array       INIT_ARRAY      0000000000003d70 002d70 000008 08  WA  0   0  8
  [22] .fini_array       FINI_ARRAY      0000000000003d78 002d78 000008 08  WA  0   0  8
  [23] .dynamic          DYNAMIC         0000000000003d80 002d80 0001f0 10  WA  7   0  8
  [24] .got              PROGBITS        0000000000003f70 002f70 000090 08  WA  0   0  8
  [25] .data             PROGBITS        0000000000004000 003000 000014 00  WA  0   0  8
  [26] .bss              NOBITS          0000000000004020 003014 001028 00  WA  0   0 32
  [27] .comment          PROGBITS        0000000000000000 003014 00002d 01  MS  0   0  1
  [28] .symtab           SYMTAB          0000000000000000 003048 0004e0 18     29  21  8
  [29] .strtab           STRTAB          0000000000000000 003528 0002cf 00      0   0  1
  [30] .shstrtab         STRTAB          0000000000000000 0037f7 00011a 00      0   0  1
```

- New sections for dynamic linking: `.interp`, `.dynsym`, `.plt`, `.got`, `.dynamic`. Every allocated section now has an address.

---

## Segments: the loader's view

```sh
readelf -l -W prog
readelf -d prog | head -8
```

```output

Elf file type is DYN (Position-Independent Executable file)
Entry point 0x1250
There are 13 program headers, starting at offset 64

Program Headers:
  Type           Offset   VirtAddr           PhysAddr           FileSiz  MemSiz   Flg Align
  PHDR           0x000040 0x0000000000000040 0x0000000000000040 0x0002d8 0x0002d8 R   0x8
  INTERP         0x000318 0x0000000000000318 0x0000000000000318 0x00001c 0x00001c R   0x1
      [Requesting program interpreter: /lib64/ld-linux-x86-64.so.2]
  LOAD           0x000000 0x0000000000000000 0x0000000000000000 0x000890 0x000890 R   0x1000
  LOAD           0x001000 0x0000000000001000 0x0000000000001000 0x00053d 0x00053d R E 0x1000
  LOAD           0x002000 0x0000000000002000 0x0000000000002000 0x000260 0x000260 R   0x1000
  LOAD           0x002d70 0x0000000000003d70 0x0000000000003d70 0x0002a4 0x0012d8 RW  0x1000
  DYNAMIC        0x002d80 0x0000000000003d80 0x0000000000003d80 0x0001f0 0x0001f0 RW  0x8
  NOTE           0x000338 0x0000000000000338 0x0000000000000338 0x000030 0x000030 R   0x8
  NOTE           0x000368 0x0000000000000368 0x0000000000000368 0x000044 0x000044 R   0x4
  GNU_PROPERTY   0x000338 0x0000000000000338 0x0000000000000338 0x000030 0x000030 R   0x8
  GNU_EH_FRAME   0x00210c 0x000000000000210c 0x000000000000210c 0x000044 0x000044 R   0x4
  GNU_STACK      0x000000 0x0000000000000000 0x0000000000000000 0x000000 0x000000 RW  0x10
  GNU_RELRO      0x002d70 0x0000000000003d70 0x0000000000003d70 0x000290 0x000290 R   0x1

 Section to Segment mapping:
  Segment Sections...
   00     
   01     .interp 
   02     .interp .note.gnu.property .note.gnu.build-id .note.ABI-tag .gnu.hash .dynsym .dynstr .gnu.version .gnu.version_r .rela.dyn .rela.plt 
   03     .init .plt .plt.got .plt.sec .text .fini 
   04     .rodata .eh_frame_hdr .eh_frame 
   05     .init_array .fini_array .dynamic .got .data .bss 
   06     .dynamic 
   07     .note.gnu.property 
   08     .note.gnu.build-id .note.ABI-tag 
   09     .note.gnu.property 
   10     .eh_frame_hdr 
   11     
   12     .init_array .fini_array .dynamic .got 

Dynamic section at offset 0x2d80 contains 27 entries:
  Tag        Type                         Name/Value
 0x0000000000000001 (NEEDED)             Shared library: [libc.so.6]
 0x000000000000000c (INIT)               0x1000
 0x000000000000000d (FINI)               0x1530
 0x0000000000000019 (INIT_ARRAY)         0x3d70
 0x000000000000001b (INIT_ARRAYSZ)       8 (bytes)
```

- Four LOAD segments: `R`, `R E`, `R`, `RW`. Code is never writable, data never executable.
- `INTERP` names the dynamic loader; `NEEDED` tells it to load `libc.so.6`.

---

## .bss costs no file space

```c bss.c
// bss.c: a 16 MiB array of zeros. It lives in .bss: the file only records its size.
// (A global, not static: the compiler must keep it even though main barely uses it.)
char buf[16 << 20];

int main(void) {
    buf[0] = 1;
    return buf[0] - 1;
}
```

```c data.c
// data.c: the same 16 MiB array, but one byte is non-zero. Now it lives in .data,
// and every byte of it is stored in the file.
char buf[16 << 20] = {1};

int main(void) {
    buf[1] = 1;
    return buf[0] - 1;
}
```

```sh
gcc -O2 bss.c -o bss
gcc -O2 data.c -o data
stat -c '%n %s bytes' bss data
size bss data
```

```output
bss 15800 bytes
data 16793040 bytes
   text	   data	    bss	    dec	    hex	filename
   1217	    544	16777248	16779009	1000701	bss
   1233	16777776	      8	16779017	1000709	data
```

- One non-zero byte moves the whole 16 MiB array from `.bss` to `.data`, and into the file.
- Keep the arrays global: a `static` array the compiler can prove unused may be removed entirely.

---

## Symbols

```sh
readelf -s prog.o
```

```output

Symbol table '.symtab' contains 33 entries:
   Num:    Value          Size Type    Bind   Vis      Ndx Name
     0: 0000000000000000     0 NOTYPE  LOCAL  DEFAULT  UND 
     1: 0000000000000000     0 FILE    LOCAL  DEFAULT  ABS prog.c
     2: 0000000000000000     0 SECTION LOCAL  DEFAULT    1 .text
     3: 0000000000000000     0 SECTION LOCAL  DEFAULT    4 .bss
     4: 0000000000000000   466 FUNC    LOCAL  DEFAULT    1 show_maps
     5: 0000000000000000     0 SECTION LOCAL  DEFAULT    7 .text.startup
     6: 0000000000000000  4096 OBJECT  LOCAL  DEFAULT    4 scratch
     7: 0000000000000000     0 NOTYPE  LOCAL  DEFAULT    5 .LC0
     8: 000000000000000f     0 NOTYPE  LOCAL  DEFAULT    5 .LC1
     9: 0000000000000011     0 NOTYPE  LOCAL  DEFAULT    5 .LC2
    10: 0000000000000021     0 NOTYPE  LOCAL  DEFAULT    5 .LC3
    11: 000000000000003d     0 NOTYPE  LOCAL  DEFAULT    5 .LC4
    12: 0000000000000054     0 NOTYPE  LOCAL  DEFAULT    5 .LC5
    13: 0000000000000072     0 NOTYPE  LOCAL  DEFAULT    5 .LC6
    14: 0000000000000088     0 NOTYPE  LOCAL  DEFAULT    5 .LC7
    15: 00000000000000a0     0 NOTYPE  LOCAL  DEFAULT    5 .LC8
    16: 00000000000000b6     0 NOTYPE  LOCAL  DEFAULT    5 .LC9
    17: 0000000000000000     0 NOTYPE  LOCAL  DEFAULT    6 .LC10
    18: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND readlink
    19: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND strrchr
    20: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND fopen
    21: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND fgets
    22: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND __isoc99_sscanf
    23: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND strcmp
    24: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND __printf_chk
    25: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND fclose
    26: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND __stack_chk_fail
    27: 0000000000000000   193 FUNC    GLOBAL DEFAULT    7 main
    28: 0000000000000000     4 OBJECT  GLOBAL DEFAULT    3 counter
    29: 0000000000000000    11 OBJECT  GLOBAL DEFAULT    9 greeting
    30: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND add
    31: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND calls
    32: 0000000000000000     0 NOTYPE  GLOBAL DEFAULT  UND puts
```

- `add` and `calls` are `UND`: used here, defined in `util.c`. `scratch` is `LOCAL` because it is `static`.
- `printf` became `__printf_chk` (Ubuntu's default `_FORTIFY_SOURCE`) or `puts` (a constant string ending in a newline).

---

## Relocations

```sh
readelf -r prog.o
objdump -d -r --no-show-raw-insn prog.o | grep -A13 '<main>:'
```

```output

Relocation section '.rela.text' at offset 0x8b8 contains 14 entries:
  Offset          Info           Type           Sym. Value    Sym. Name + Addend
00000000000a  000700000002 R_X86_64_PC32     0000000000000000 .LC0 - 4
000000000049  001200000004 R_X86_64_PLT32    0000000000000000 readlink - 4
000000000064  001300000004 R_X86_64_PLT32    0000000000000000 strrchr - 4
00000000006b  000800000002 R_X86_64_PC32     000000000000000f .LC1 - 4
000000000072  000900000002 R_X86_64_PC32     0000000000000011 .LC2 - 4
000000000087  001400000004 R_X86_64_PLT32    0000000000000000 fopen - 4
0000000000ac  001500000004 R_X86_64_PLT32    0000000000000000 fgets - 4
0000000000d9  000a00000002 R_X86_64_PC32     0000000000000021 .LC3 - 4
000000000161  001600000004 R_X86_64_PLT32    0000000000000000 __isoc99_sscanf - 4
00000000016c  001700000004 R_X86_64_PLT32    0000000000000000 strcmp - 4
00000000018a  000b00000002 R_X86_64_PC32     000000000000003d .LC4 - 4
000000000194  001800000004 R_X86_64_PLT32    0000000000000000 __printf_chk - 4
0000000001a4  001900000004 R_X86_64_PLT32    0000000000000000 fclose - 4
0000000001ce  001a00000004 R_X86_64_PLT32    0000000000000000 __stack_chk_fail - 4

Relocation section '.rela.text.startup' at offset 0xa08 contains 22 entries:
  Offset          Info           Type           Sym. Value    Sym. Name + Addend
000000000007  001c00000002 R_X86_64_PC32     0000000000000000 counter - 4
000000000013  001d00000002 R_X86_64_PC32     0000000000000000 greeting - 4
000000000019  000300000002 R_X86_64_PC32     0000000000000000 .bss - 5
00000000001f  001e00000004 R_X86_64_PLT32    0000000000000000 add - 4
000000000026  001f00000002 R_X86_64_PC32     0000000000000000 calls - 4
000000000030  000c00000002 R_X86_64_PC32     0000000000000054 .LC5 - 4
000000000038  001c00000002 R_X86_64_PC32     0000000000000000 counter - 4
000000000044  001800000004 R_X86_64_PLT32    0000000000000000 __printf_chk - 4
00000000004b  001b00000002 R_X86_64_PC32     0000000000000000 main - 4
000000000052  000d00000002 R_X86_64_PC32     0000000000000072 .LC6 - 4
00000000005e  001800000004 R_X86_64_PLT32    0000000000000000 __printf_chk - 4
00000000006f  000e00000002 R_X86_64_PC32     0000000000000088 .LC7 - 4
000000000074  001800000004 R_X86_64_PLT32    0000000000000000 __printf_chk - 4
00000000007b  001c00000002 R_X86_64_PC32     0000000000000000 counter - 4
000000000082  000f00000002 R_X86_64_PC32     00000000000000a0 .LC8 - 4
00000000008e  001800000004 R_X86_64_PLT32    0000000000000000 __printf_chk - 4
000000000095  000300000002 R_X86_64_PC32     0000000000000000 .bss - 4
00000000009c  001000000002 R_X86_64_PC32     00000000000000b6 .LC9 - 4
0000000000a8  001800000004 R_X86_64_PLT32    0000000000000000 __printf_chk - 4
0000000000af  001100000002 R_X86_64_PC32     0000000000000000 .LC10 - 4
0000000000b4  002000000004 R_X86_64_PLT32    0000000000000000 puts - 4
0000000000b9  000200000002 R_X86_64_PC32     0000000000000000 .text - 4

Relocation section '.rela.eh_frame' at offset 0xc18 contains 2 entries:
  Offset          Info           Type           Sym. Value    Sym. Name + Addend
000000000020  000200000002 R_X86_64_PC32     0000000000000000 .text + 0
000000000070  000500000002 R_X86_64_PC32     0000000000000000 .text.startup + 0
0000000000000000 <main>:
   0:	endbr64
   4:	push   %rbx
   5:	mov    0x0(%rip),%edi        # b <main+0xb>
			7: R_X86_64_PC32	counter-0x4
   b:	mov    $0x1,%esi
  10:	lea    0x0(%rip),%rbx        # 17 <main+0x17>
			13: R_X86_64_PC32	greeting-0x4
  17:	movb   $0x1,0x0(%rip)        # 1e <main+0x1e>
			19: R_X86_64_PC32	.bss-0x5
  1e:	call   23 <main+0x23>
			1f: R_X86_64_PLT32	add-0x4
  23:	mov    0x0(%rip),%r8d        # 2a <main+0x2a>
			26: R_X86_64_PC32	calls-0x4
```

- In the object file every displacement is 0; each relocation names the symbol and an addend of -4 (rip points past the 4-byte field).

---

## After linking

```sh
objdump -d --no-show-raw-insn prog | grep -A9 '<main>:'
nm prog | grep -w -E '_start|main|add|counter|calls'
```

```output
0000000000001180 <main>:
    1180:	endbr64
    1184:	push   %rbx
    1185:	mov    0x2e85(%rip),%edi        # 4010 <counter>
    118b:	mov    $0x1,%esi
    1190:	lea    0xf69(%rip),%rbx        # 2100 <greeting>
    1197:	movb   $0x1,0x2ea2(%rip)        # 4040 <scratch>
    119e:	call   1520 <add>
    11a3:	mov    0x3e96(%rip),%r8d        # 5040 <calls>
    11aa:	mov    %rbx,%rdx
0000000000001520 T add
0000000000005040 B calls
0000000000004010 D counter
0000000000001180 T main
0000000000001250 T _start
```

- The call field was filled with S + A - P = 0x1520 - 4 - 0x119f = 0x37d; 0x11a3 + 0x37d = 0x1520, `add`.
- The entry point 0x1250 is `_start`, not `main`.

---

## strip: sections are for tools

```sh
strip -o prog.stripped prog
stat -c '%n %s bytes' prog prog.stripped
readelf -h prog prog.stripped | grep -E 'File|Number of section headers'
nm prog.stripped
./prog.stripped
```

```output
prog 16600 bytes
prog.stripped 14480 bytes
File: prog
  Number of section headers:         31
File: prog.stripped
  Number of section headers:         29
nm: prog.stripped: no symbols
hello, ELF: counter = 43, calls = 1
main     0x592e4fa3e180  (.text)
greeting 0x592e4fa3f100  (.rodata)
counter  0x592e4fa41010  (.data)
scratch  0x592e4fa41040  (.bss)
mappings of this file in /proc/self/maps:
  592e4fa3d000-592e4fa3e000 r--p offset 00000000  prog.stripped
  592e4fa3e000-592e4fa3f000 r-xp offset 00001000  prog.stripped
  592e4fa3f000-592e4fa40000 r--p offset 00002000  prog.stripped
  592e4fa40000-592e4fa41000 r--p offset 00002000  prog.stripped
  592e4fa41000-592e4fa42000 rw-p offset 00003000  prog.stripped
```

---

## No section headers at all

```python noshdr.py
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
```

```sh
python3 noshdr.py prog prog.nosh
readelf -S prog.nosh
./prog.nosh
```

```output
prog.nosh: same 16600 bytes, section header table removed from the header

There are no sections in this file.
hello, ELF: counter = 43, calls = 1
main     0x5b729b59f180  (.text)
greeting 0x5b729b5a0100  (.rodata)
counter  0x5b729b5a2010  (.data)
scratch  0x5b729b5a2040  (.bss)
mappings of this file in /proc/self/maps:
  5b729b59e000-5b729b59f000 r--p offset 00000000  prog.nosh
  5b729b59f000-5b729b5a0000 r-xp offset 00001000  prog.nosh
  5b729b5a0000-5b729b5a1000 r--p offset 00002000  prog.nosh
  5b729b5a1000-5b729b5a2000 r--p offset 00002000  prog.nosh
  5b729b5a2000-5b729b5a3000 rw-p offset 00003000  prog.nosh
```

- With the section header table gone, readelf sees no sections, and the program still runs: the kernel and `ld.so` only read the program headers.

---

## Cheat sheet

- `readelf -h` header, `-S` sections, `-l` segments, `-s` symbols, `-r` relocations, `-d` dynamic section, `-x` hex dump.
- `objdump -d -r` shows code with its relocations; `nm` lists symbols; `size` sums text/data/bss.
- ELF64 header: 64 bytes; program headers 56 bytes each; section headers 64 bytes each.
- Sections are the linker's view, segments the loader's view; only segments are needed at run time.
- `.bss` has no file bytes: a LOAD segment's `memsz - filesz` is zero-filled.
- A PIE is type DYN; with ASLR it loads at a random base, and rip-relative code works anywhere.
- The kernel maps LOAD segments and starts `INTERP` (`ld-linux`), which loads `NEEDED` libraries, relocates, applies RELRO and jumps to `_start`.

Next: **arch07_linking_loading**, linking and loading.
