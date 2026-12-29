#!/bin/sh
# Reproduces every command shown in linux11. Run on a small VPS (Ubuntu 24.04, kernel 6.8,
# gcc 13.3, strace 6.8, 2 vCPU).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'gcc --version | head -1; uname -r; nproc'

echo '--- 1. two threads, one process'
r 'gcc -O2 -Wall -Wextra two.c -o two'
r './two'
r 'gcc -O2 -Wall -Wextra forked.c -o forked'
r './forked'

echo '--- 2. what the kernel is asked for'
r 'strace -f -e trace=mmap,mprotect,clone3 ./two 2>&1 | tail -n 14'

echo '--- 3. a lock that nobody fights over'
r 'gcc -O2 -Wall -Wextra quiet.c -o quiet'
r './quiet'
r 'strace -f -e trace=futex ./quiet'

echo '--- 4. a lock that somebody has to wait for'
r 'gcc -O2 -Wall -Wextra wait.c -o wait'
r 'strace -f -r -e trace=futex,write,clock_nanosleep ./wait'

echo '--- 5. our own mutex'
r 'gcc -O2 -Wall -Wextra mini.c -o mini'
r './mini nolock; ./mini nolock; ./mini nolock'
r './mini; ./mini; ./mini'

rm -f two forked quiet wait mini
