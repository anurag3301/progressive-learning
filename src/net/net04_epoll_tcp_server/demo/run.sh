#!/bin/sh
# Reproduces every command shown in net04. Run on a small VPS (Ubuntu 24.04, kernel 6.8,
# g++ 13.3, 2 vCPU Xeon E5-2680 v4). Everything uses loopback on one host; timings vary
# from run to run. Each server runs in the background; SIGTERM makes it print its counters.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
start() { a="$*"; echo "\$ ./server 5600${a:+ $a} &"; ./server 5600 "$@" > out/server.txt 2>&1 & SPID=$!; sleep 0.3; }
stop() { echo "\$ kill -TERM %1"; kill -TERM $SPID; wait $SPID; cat out/server.txt; echo; }

r "uname -r"
r "g++ --version | head -1"
r g++ -std=c++17 -O2 -Wall -Wextra -o server server.cpp
r g++ -std=c++17 -O2 -Wall -Wextra -o load load.cpp

# 1. many small round trips at once
start
r ./load 5600 1000 20 512
stop

# 2. a client that does not read: the server buffers, pauses reading, waits for EPOLLOUT
start
r ./load 5600 slow 16
stop

# 3. big messages and a tiny send buffer: partial writes are normal
start tiny
r ./load 5600 50 20 65536
stop

# 4. the naive server: fine with small messages...
start naive
r ./load 5600 1000 20 512
stop

# ...and losing data as soon as a send is partial
start naive tiny
r ./load 5600 50 20 65536
stop

# 5. what the server asks the kernel (strace counts syscalls; it slows the server down)
echo "\$ strace -c -o out/strace.txt ./server 5600 &"
strace -c -o out/strace.txt ./server 5600 > out/server.txt 2>&1 & SPID=$!
sleep 0.5
r ./load 5600 200 20 512
echo "\$ pkill -TERM -x server   # the server itself, not strace"; pkill -TERM -x server; wait $SPID; cat out/server.txt; echo
r "head -12 out/strace.txt"

rm -f server load
