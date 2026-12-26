#!/bin/sh
# Reproduces every command shown in linux09 (timerfd, eventfd, signalfd). Run on a small
# VPS (Ubuntu 24.04, kernel 6.8, gcc 13.3, glibc 2.39, strace 6.8, 2 vCPU). Timings vary.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }
W="-O2 -Wall -Wno-unused-result"

r uname -r
r "gcc --version | head -1"

echo '--- 1. timerfd'
r gcc $W timer.c -o timer
r ./timer
r gcc $W drift.c -o drift
r ./drift

echo '--- 2. eventfd'
r gcc $W event.c -o event
r ./event

echo '--- 3. signalfd'
r gcc $W sig.c -o sig
r ./sig
r "./sig noblock; echo exit status \$?"

echo '--- 4. all three in one epoll loop'
r gcc $W -pthread loop.c -o loop
r "./loop & sleep 0.55; kill -HUP \$!; sleep 0.8; kill -TERM \$!; wait"
r "strace -f -o st.txt timeout -s TERM 0.25 ./loop"
r "grep -oE '(signalfd4|timerfd_|eventfd2|epoll_ctl|epoll_wait).*' st.txt | head -14"

echo '--- 5. mistakes'
r gcc $W spin.c -o spin
r ./spin
r gcc $W inherit.c -o inherit
r ./inherit

echo '--- 6. a look from outside'
r gcc $W look.c -o look
r ./look

echo '--- 7. cost (measured on a small VPS; varies)'
r gcc $W -pthread bench.c -o bench
r ./bench
r ./bench

rm -f timer drift event sig loop spin inherit look bench st.txt
