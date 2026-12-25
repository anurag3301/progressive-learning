#!/bin/sh
# Reproduces every command shown in net05. Run on a small VPS (Ubuntu 24.04, kernel 6.8,
# g++ 13.3, Python 3.12, 2 vCPU Xeon E5-2680 v4). Loopback only; dates and timings vary.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
start() {
    echo "\$ ./server 8080 $* &"
    ./server 8080 "$@" > server.log 2>&1 &
    SPID=$!
    sleep 0.3
}
stop() { echo "\$ kill %1"; kill $SPID; wait $SPID; cat server.log; echo; }

r "uname -r"
r "g++ --version | head -1"
r g++ -std=c++17 -O2 -Wall -Wextra -o server server.cpp
r g++ -std=c++17 -O2 -Wall -Wextra -o bench bench.cpp

start 10
r python3 raw.py 8080 get
r python3 raw.py 8080 split
r python3 raw.py 8080 pipeline
r python3 raw.py 8080 close
r python3 raw.py 8080 post
r python3 raw.py 8080 chunked
r python3 raw.py 8080 files
r python3 raw.py 8080 errors
r python3 std_client.py 8080
stop

# the framing bug: one read() is not one request
start naive
r python3 raw.py 8080 get
r python3 raw.py 8080 split
r python3 raw.py 8080 pipeline
stop

# a client that never finishes its request
start 3
r python3 raw.py 8080 slow
stop

# 2000, not more: every closed connection lingers in TIME_WAIT, and this VPS's firewall
# tracks at most 5632 connections (net.netfilter.nf_conntrack_max)
start 10
r ./bench 8080 2000
stop
rm -f server bench server.log
