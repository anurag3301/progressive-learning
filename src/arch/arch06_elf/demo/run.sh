#!/bin/sh
# Reproduces every command shown in arch06. Run on a small VPS (Ubuntu 24.04,
# kernel 6.8, gcc 13.3, binutils 2.42, glibc 2.39, Python 3.12, x86-64).
# Addresses change on every run (ASLR); offsets inside the file do not.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }

r gcc --version \| head -1
r readelf --version \| head -1

echo '--- 1. build: two objects, one executable'
r gcc -O2 -Wall -c prog.c util.c
r gcc prog.o util.o -o prog
r ./prog
r file prog.o prog

echo '--- 2. the ELF header'
r od -A x -t x1 -N 64 prog
r readelf -h prog
r python3 elfhdr.py prog

echo '--- 3. sections (linker view)'
r readelf -S -W prog.o
r "readelf -S -W prog | grep -E '^ +\[|Nr'"
r readelf -x .rodata prog.o

echo '--- 4. segments (loader view)'
r readelf -l -W prog
r "readelf -d prog | head -8"

echo '--- 5. symbols and relocations'
r readelf -s prog.o
r readelf -r prog.o
r "objdump -d -r --no-show-raw-insn prog.o | grep -A13 '<main>:'"
r "objdump -d --no-show-raw-insn prog | grep -A9 '<main>:'"
r "nm prog | grep -w -E '_start|main|add|counter|calls'"

echo '--- 6. .bss costs no file space'
r gcc -O2 bss.c -o bss
r gcc -O2 data.c -o data
r "stat -c '%n %s bytes' bss data"
r size bss data

echo '--- 7. sections are optional at run time'
r strip -o prog.stripped prog
r "stat -c '%n %s bytes' prog prog.stripped"
r "readelf -h prog prog.stripped | grep -E 'File|Number of section headers'"
r nm prog.stripped
r ./prog.stripped
r python3 noshdr.py prog prog.nosh
r readelf -S prog.nosh
r ./prog.nosh

rm -f prog prog.o util.o prog.stripped prog.nosh bss data
