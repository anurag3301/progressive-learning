#!/bin/sh
# Reproduces every command shown in net03 on a small VPS (Ubuntu 24.04, kernel 6.8,
# GCC 13.3, strace 6.8). The DNS queries go to the first nameserver in /etc/resolv.conf
# (on this VPS a public resolver, not a local stub). Packet capture needs root and was
# not run here: capture.sh has the tcpdump/tshark commands for a machine where you may.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r "gcc --version | head -1"
r "grep -E '^nameserver' /etc/resolv.conf"

# 1. datagrams vs a byte stream
r gcc -O2 -Wall dgram.c -o dgram
r ./dgram

# 2. a DNS query built by hand, and the reply decoded
r gcc -O2 -Wall dnsq.c -o dnsq
r ./dnsq example.com
r ./dnsq www.github.com
r ./dnsq no-such-name.example.com
r ./dnsq no-such-name.invalid

# 3. the same bytes at the system call boundary
r "strace -x -s 128 -e trace=sendto,recvfrom ./dnsq example.com 2>&1 >/dev/null"

# 4. what the C library resolver does for us
r "getent ahostsv4 example.com"
r "strace -f -e trace=socket,connect,sendto,sendmmsg,recvfrom getent ahostsv4 example.com 2>&1 >/dev/null | grep -v '^+++'"
rm -f dgram dnsq
