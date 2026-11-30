#!/bin/sh
# Reproduces every command shown in linux02. Run on Linux (small VPS: Ubuntu 24.04,
# kernel 6.8, gcc 13.3, strace 6.8). stdin is /dev/null and stdout/stderr go
# through `| cat`, so fds 0-2 look the same in every environment.
set -x
uname -r
gcc --version | head -1
gcc -O2 -Wall -Wno-unused-result fdtable.c -o fdtable && ./fdtable </dev/null 2>&1 | cat
gcc -O2 -Wall -Wno-unused-result offsets.c -o offsets && ./offsets
gcc -O2 -Wall -Wno-unused-result cloexec.c -o cloexec && ./cloexec </dev/null 2>&1 | cat
gcc -O2 -Wall -Wno-unused-result partial.c -o partial && ./partial
gcc -O2 -Wall leak.c -o leak
ulimit -n
(ulimit -n 1024; ./leak)
# shell redirection, seen from the kernel (first 4 lines are the dynamic loader)
strace -f -e trace=openat,fcntl,dup2,close,write sh -c 'echo hi > out.txt' 2>&1 | tail -n +5
H=/usr/src/linux-headers-$(uname -r)/include/linux
grep -n -A7 '^struct fdtable {' $H/fdtable.h
grep -n -e '^struct file {' -e 'f_pos;' -e '	unsigned int		f_flags;' -e 'f_mode;' -e 'f_inode;' $H/fs.h | head -5
rm -f fdtable offsets cloexec partial leak a.txt b.txt c.txt two.txt dup.txt fork.txt log.txt keep.txt gone.txt out.txt
