#!/bin/sh
# Reproduces every command shown in net10. Run on a small VPS (Ubuntu 24.04, kernel 6.8,
# g++ 13.3, 2 vCPU Xeon E5-2680 v4). Loopback on one host; timings vary from run to run.
# The epoll server and the load generator are the ones from net04.
# Keep the number of connections small: a firewall with connection tracking remembers closed
# ones for a while, and when its table is full (5632 entries here) new connections are dropped.
N=../../net04_epoll_tcp_server/demo
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }
start() { echo "\$ $* &"; "$@" > server.log 2>&1 & SPID=$!; sleep 0.4; }
stop() { echo '$ kill -TERM %1'; kill -TERM $SPID; wait $SPID; cat server.log; echo; }
trace() { # strace counts the syscalls; it slows the server down
    p=$1; shift; echo "\$ strace -f -c -o trace.txt $* &"
    strace -f -c -o trace.txt "$@" > server.log 2>&1 & SPID=$!; sleep 0.6
    sh -c "./load $p 100 100 512" > load.log 2>&1; echo "\$ ./load $p 100 100 512"; cat load.log
    pkill -TERM -x "$(basename "$1")"; wait $SPID; echo "\$ head -7 trace.txt"; head -7 trace.txt; echo; }

r "uname -r; cat /proc/sys/kernel/io_uring_disabled"
r "g++ -std=c++17 -O2 -Wall -o first first.cpp && ./first"
r "strace ./first 2>&1 | grep -E 'io_uring|^(read|write|recv).*hello'"

echo '--- 1. the server, one request per operation'
r "g++ -std=c++17 -O2 -Wall -o echo echo.cpp"
r "g++ -std=c++17 -O2 -Wall -o multi multi.cpp"
r "g++ -std=c++17 -O2 -o load $N/load.cpp && g++ -std=c++17 -O2 -o server $N/server.cpp"
start ./echo 5601
r ./load 5601 200 100 512
stop
start ./echo 5601
r ./load 5601 slow 16
stop

echo '--- 2. multishot and a buffer ring'
start ./multi 5602
r ./load 5602 200 100 512
stop
start ./multi 5602 8
r ./load 5602 50 20 512
stop

echo '--- 3. syscalls: 10000 round trips, 100 connections'
trace 5600 ./server 5600
trace 5601 ./echo 5601
trace 5602 ./multi 5602

echo '--- 4. speed: three runs each (measured on a small VPS)'
speed() { "$@" > /dev/null 2>&1 & SPID=$!; sleep 0.4
    for c in 1 100; do for i in 1 2 3; do
        printf '%-9s %4d clients  ' "$1" $c; ./load $2 $c $((c == 1 ? 10000 : 500)) 512 | tail -1; done; done
    kill -TERM $SPID; wait $SPID; }
echo '$ ./load PORT CLIENTS ROUNDS 512      # 1 x 10000 and 100 x 500 round trips'
speed ./server 5600
speed ./echo 5601
speed ./multi 5602
echo

echo '--- 5. who owns the buffer?'
r "g++ -std=c++17 -O2 -Wall -o lifetime lifetime.cpp && ./lifetime"
r "g++ -std=c++17 -g -fsanitize=address -o lifetime_asan lifetime.cpp && ./lifetime_asan; echo exit status \$?"

rm -f first echo multi load server lifetime lifetime_asan server.log load.log trace.txt
