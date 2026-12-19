#!/bin/sh
# Reproduces every command shown in net09 (zero-copy I/O). Run on a small VPS
# (Ubuntu 24.04, kernel 6.8, gcc 13.3, 2 vCPU Xeon E5-2680 v4). Everything uses
# loopback on one host; timings vary from run to run. big.bin is deleted at the end.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }
r "uname -r"
r "gcc --version | head -1"
r gcc -O2 -Wall -o zc zc.c
r "head -c 128M /dev/urandom > big.bin && ls -l big.bin"
r "cat big.bin > /dev/null"
r "for m in rw mmap sendfile splice zerocopy; do ./zc \$m big.bin; done"
r "for m in rw mmap sendfile splice zerocopy; do ./zc \$m big.bin; done"
r "for m in rw mmap sendfile splice zerocopy; do ./zc \$m big.bin; done"
r "strace -s 0 -e trace=read,write ./zc rw big.bin 2>&1 | grep -E '^(read\\(3|write\\(5)' | head -4"
r "strace -e signal=none -e trace=sendfile ./zc sendfile big.bin 2>&1"
r "strace -e trace=splice ./zc splice big.bin 2>&1 | head -4"
r "strace -c -e trace=read,write,sendfile,splice,sendto,recvmsg ./zc rw big.bin 2>&1 | tail -6"
r "strace -c -e trace=read,write,sendfile,splice,sendto,recvmsg ./zc zerocopy big.bin 2>&1 | tail -8"
r "cat /proc/sys/net/core/optmem_max"
rm -f zc big.bin
