#!/bin/sh
# Reproduces every command shown in arch08 (calling conventions). Run on a small VPS:
# Ubuntu 24.04, x86-64, gcc 13.3, clang 18.1 (as AArch64 cross compiler), gdb 15.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }

r "gcc --version | head -1"
r "clang --version | head -1"

echo '--- 1. arguments, x86-64'
r "gcc -O2 -fcf-protection=none -c args.c -o args.o"
r "objdump -d --no-show-raw-insn -M intel args.o | tail -n +7"

echo '--- 2. the same file for AArch64'
r "clang --target=aarch64-linux-gnu -O2 -c args.c -o args.arm.o"
r "llvm-objdump-18 -d --no-show-raw-insn args.arm.o | tail -n +6"

echo '--- 3. returning structs'
r "gcc -O2 -fcf-protection=none -c structs.c -o structs.o"
r "objdump -d --no-show-raw-insn -M intel structs.o | tail -n +7"
r "clang --target=aarch64-linux-gnu -O2 -c structs.c -o structs.arm.o"
r "llvm-objdump-18 -d --no-show-raw-insn structs.arm.o | tail -n +6"

echo '--- 4. one call, step by step'
r "gcc -g -O0 step.c -o step"
r "objdump -d --no-show-raw-insn -M intel --disassemble=add3 step | grep '^ '"
r "gdb -q -batch -x step.gdb ./step"

echo '--- 5. frame pointers: a backtrace by hand'
r "gcc -O1 -fno-omit-frame-pointer -no-pie walk.c -o walk"
r "./walk"
r "nm -n walk | grep -E ' T (main|middle|inner|walk)$'"

echo '--- 6. the red zone'
r "gcc -O2 -fcf-protection=none -c redzone.c -o redzone.o"
r "objdump -d --no-show-raw-insn -M intel redzone.o | tail -n +7"
r "gcc -O2 -fcf-protection=none -mno-red-zone -c redzone.c -o noredzone.o"
r "objdump -d --no-show-raw-insn -M intel noredzone.o | tail -n +7"

echo '--- 7. breaking the callee-saved promise'
r "gcc -O2 -fcf-protection=none clobber_main.c clobber.S -o clobber"
r "objdump -d --no-show-raw-insn -M intel --disassemble=total clobber | grep '^ '"
r "./clobber"

echo '--- 8. a misaligned stack'
r "gcc -O2 align_main.c align.S -o align"
r "./align"
r "gdb -q -batch -ex 'set disassembly-flavor intel' -ex run -ex 'x/i \$pc' -ex 'p \$rsp' ./align 2>&1 | tail -n 5"

echo '--- 9. variadic calls'
r "gcc -O2 -fcf-protection=none -c variadic.c -o variadic.o"
r "objdump -dr --no-show-raw-insn -M intel variadic.o | tail -n +7"

rm -f args.o args.arm.o structs.o structs.arm.o step walk redzone.o noredzone.o clobber align variadic.o
