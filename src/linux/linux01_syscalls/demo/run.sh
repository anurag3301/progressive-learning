#!/bin/sh
# Every command shown in linux01 (WSL2 Ubuntu 24.04, kernel 6.18 WSL, gcc 13.3, strace 6.8)
set -x
uname -r
gcc -O2 -o hello hello.c && gcc -O2 -o raw raw.c && gcc -O2 -o buffered buffered.c && gcc -O2 -o cost cost.c
./hello
strace ./hello
strace -c ./hello
./raw
strace -e trace=write,open,openat ./raw > /dev/null
strace -e trace=write ./buffered > out.txt
strace -e trace=write ./buffered flush > out.txt
strace -f -c -e trace=clock_gettime,getppid ./cost
./cost
./cost
grep -c . /proc/self/maps >/dev/null; grep vdso /proc/self/maps
rm -f hello raw buffered cost out.txt
