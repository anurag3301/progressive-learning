#!/bin/sh
# Reproduces every command shown in linux07. Run on a small VPS (Ubuntu 24.04,
# kernel 6.8, gcc 13.3, glibc 2.39, strace 6.8, x86-64). Timings vary between runs.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }

r uname -r
r gcc --version \| head -1
r ldd --version \| head -1

echo '--- 1. the problem: blocking reads in a fixed order'
r gcc -O2 -Wall blocking.c -o blocking
r ./blocking

echo '--- 2. select, poll and epoll ask the same question'
r gcc -O2 -Wall three_apis.c -o three_apis
r ./three_apis

echo '--- 3. select and FD_SETSIZE'
r gcc -O2 -Wall fdsetsize.c -o fdsetsize
r "./fdsetsize; echo exit status \$?"

echo '--- 4. one thread, many pipes'
r gcc -O2 -Wall epoll_pipes.c -o epoll_pipes
r ./epoll_pipes
r "strace -e trace=epoll_create1,epoll_ctl,epoll_wait,epoll_pwait ./epoll_pipes 2>&1 >/dev/null | head -8"

echo '--- 5. level- vs edge-triggered'
r gcc -O2 -Wall lt_et.c -o lt_et
r ./lt_et

echo '--- 6. the close/dup gotcha'
r gcc -O2 -Wall dup_gotcha.c -o dup_gotcha
r ./dup_gotcha

echo '--- 7. scaling: poll vs epoll (measured on a small VPS; varies between runs)'
r cat /proc/sys/fs/epoll/max_user_watches
r gcc -O2 -Wall scale.c -o scale
r ./scale

rm -f blocking three_apis fdsetsize epoll_pipes lt_et dup_gotcha scale core core.*
