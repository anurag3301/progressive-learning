#!/bin/sh
# Reproduces every command shown in tools11. Run on a small VPS (Ubuntu 24.04, kernel 6.8,
# clang 18.1.3, bpftool 7.4.0) as a normal user: loading is refused, and that's expected.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'clang --version | head -1'
r 'uname -r'

echo '--- 1. bytecode for something tiny'
r 'clang -O2 -target bpf -c tiny.c -o tiny.o'
r 'llvm-objdump-18 -d --no-show-raw-insn tiny.o'

echo '--- 2. count the open calls'
r 'clang -O2 -g -Wall -target bpf -I/usr/include/x86_64-linux-gnu -c count.c -o count.o'
r 'file count.o'
r 'llvm-objdump-18 -d -r --no-show-raw-insn count.o'
r 'llvm-objdump-18 -h count.o | grep -E "Name|tracepoint|maps|license|BTF"'

echo '--- 3. the careless version compiles too'
r 'clang -O2 -g -Wall -DCARELESS -target bpf -I/usr/include/x86_64-linux-gnu -c count.c -o careless.o'
r 'llvm-objdump-18 -d -r --no-show-raw-insn careless.o'

echo '--- 4. loading it needs root'
r 'cat /proc/sys/kernel/unprivileged_bpf_disabled'
r 'bpftool prog load count.o /sys/fs/bpf/count'
r 'bpftool prog list'

rm -f tiny.o count.o careless.o
