#!/bin/sh
# Reproduces every command shown in linux08 (Unix domain sockets). Run on a small VPS
# (Ubuntu 24.04, kernel 6.8, gcc 13.3, glibc 2.39, strace 6.8, 2 vCPU). Timings vary.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }
rm -f demo.sock

r uname -r
r gcc --version \| head -1

echo '--- 1. stream, datagram and seqpacket'
r gcc -O2 -Wall kinds.c -o kinds
r ./kinds

echo '--- 2. a socket with a path'
r gcc -O2 -Wall pathsock.c -o pathsock
r ./pathsock
r "ls -l demo.sock | cut -c1-10"
r stat -c "'%F'" demo.sock
r ./pathsock
r rm demo.sock

echo '--- 3. the abstract namespace'
r gcc -O2 -Wall abstract.c -o abstract
r ./abstract

echo '--- 4. passing an open file with SCM_RIGHTS'
r gcc -O2 -Wall fdsend.c -o fdsend
r gcc -O2 -Wall fdrecv.c -o fdrecv
r "printf 'line 1: opened by fdsend\nline 2: read by fdrecv\n' > secret.txt"
r "./fdsend & sleep 0.5; ./fdrecv; wait"
r ls secret.txt
r "printf 'line 1: opened by fdsend\nline 2: read by fdrecv\n' > secret.txt"
r "./fdsend > /dev/null & sleep 0.5; strace -e trace=connect,recvmsg ./fdrecv 2>&1 | grep -v '^fdrecv'; wait"

echo '--- 5. who uses Unix sockets on this machine'
r "ss -xl | wc -l"
r "ss -xl | awk '{print \$5}' | grep -E 'systemd/(journal|notify|private)|dbus' | sort | head -5"

echo '--- 6. AF_UNIX vs TCP loopback (measured on a small VPS; varies)'
r gcc -O2 -Wall bench.c -o bench
r ./bench
r ./bench

rm -f kinds pathsock abstract fdsend fdrecv bench demo.sock secret.txt
