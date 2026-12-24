#!/bin/sh
# Reproduces every command shown in tools09 (reading compiler output). Run on a small VPS:
# Ubuntu 24.04, x86-64, gcc 13.3, binutils 2.42, valgrind 3.22, 2 vCPU. Timings vary.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }

r "gcc --version | head -1"

echo '--- 1. two ways to get assembly'
r "gcc -O2 -S mix.c -o - | head -n 24"
r "gcc -O2 -S -masm=intel -fno-asynchronous-unwind-tables -fcf-protection=none mix.c -o -"
r "gcc -O2 -fcf-protection=none -c mix.c -o mix.o"
r "objdump -d mix.o | tail -n +7"
r "objdump -d -M intel mix.o | tail -n +7"

echo '--- 2. three functions at -O0'
r "gcc -O0 -fcf-protection=none -c three.c -o three0.o"
r "objdump -d -M intel --no-show-raw-insn three0.o | tail -n +7"

echo '--- 3. the same at -O2'
r "gcc -O2 -fcf-protection=none -c three.c -o three2.o"
r "objdump -d -M intel --no-show-raw-insn three2.o | tail -n +7"
r "size three0.o three2.o"

echo '--- 4. how many instructions run'
r "gcc -O0 bench.c three0.o -o bench0"
r "gcc -O0 bench.c three2.o -o bench2"
r "valgrind --tool=callgrind --callgrind-out-file=cg0 --toggle-collect=sum ./bench0 2>&1 | grep Collected"
r "valgrind --tool=callgrind --callgrind-out-file=cg2 --toggle-collect=sum ./bench2 2>&1 | grep Collected"
r "./bench0 300000; ./bench0 300000"
r "./bench2 300000; ./bench2 300000"

echo '--- 5. patterns'
r "gcc -O2 -fcf-protection=none -c patterns.c -o patterns.o"
r "objdump -dr -M intel --no-show-raw-insn patterns.o | tail -n +7"

echo '--- 6. what disappears'
r "gcc -O2 -fcf-protection=none -c gone.c -o gone.o"
r "objdump -d -M intel --no-show-raw-insn gone.o | tail -n +7"

echo '--- 7. why is it loaded twice?'
r "gcc -O2 -fcf-protection=none -c alias.c -o alias.o"
r "objdump -d -M intel --no-show-raw-insn alias.o | tail -n +7"

echo '--- 8. source and assembly together'
r "gcc -g -O1 -fcf-protection=none -c three.c -o three1g.o"
r "objdump -S -M intel --no-show-raw-insn --disassemble=clamp three1g.o | tail -n +7"

rm -f mix.o three0.o three2.o bench0 bench2 cg0 cg2 patterns.o gone.o alias.o three1g.o
