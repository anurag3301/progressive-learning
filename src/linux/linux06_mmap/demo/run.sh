#!/bin/sh
# Reproduces every command shown in linux06 (mmap and shared memory). Run on a small VPS
# (Ubuntu 24.04, kernel 6.8, glibc 2.39, gcc 13.3, 2 vCPU). Timings vary between runs.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
CF="-O2 -Wall -Wno-unused-result"
r "uname -r && gcc --version | head -1 && ldd --version | head -1 && nproc"
r "gcc $CF kinds.c -o kinds && ./kinds | sed \"s|\$PWD|.|\""
r "gcc $CF sharedfile.c -o sharedfile && ./sharedfile && cat data.txt"
r "gcc $CF sigbus.c -o sigbus && ./sigbus; echo \"exit status \$?\""

# a counter in POSIX shared memory, used by two processes at once (no -lrt needed)
r "gcc $CF counter.c -o counter && ./counter init && ls -l /dev/shm/pl_counter"
r "strace -e trace=openat,ftruncate,mmap ./counter show 2>&1 | grep -E 'shm|MAP_SHARED|counter ='"
r "./counter add plain 1000000 & ./counter add plain 1000000 & wait; ./counter show"
r "./counter reset; ./counter add atomic 1000000 & ./counter add atomic 1000000 & wait; ./counter show"
r "./counter reset; ./counter add mutex 1000000 & ./counter add mutex 1000000 & wait; ./counter show"
r "./counter reset; ./counter add plain 1000000; ./counter show"
r "./counter unlink; ls /dev/shm/pl_counter"

# malloc and mmap
r "gcc $CF bigalloc.c -o bigalloc && strace -e trace=brk,mmap,munmap ./bigalloc 2>&1 | sed -n '/main starts/,/main ends/p'"
rm -f kinds sharedfile sigbus counter bigalloc data.txt small.bin
