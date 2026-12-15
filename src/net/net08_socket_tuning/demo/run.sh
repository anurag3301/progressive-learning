#!/bin/sh
# Reproduces every command shown in net08 (socket options). Run on a small VPS
# (Ubuntu 24.04, kernel 6.8, gcc 13.3, 2 vCPU Xeon E5-2680 v4). Everything uses
# loopback on one host; timings vary from run to run.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }
r "uname -r"
r "gcc --version | head -1"
r gcc -O2 -Wall -o nodelay nodelay.c
r gcc -O2 -Wall -o sockopts sockopts.c
r gcc -O2 -Wall -o reuse reuse.c
r ./nodelay nagle 20
r ./nodelay nodelay 20
r ./nodelay writev 20
r "strace -T -e trace=write,read ./nodelay nagle 3 2>&1 | grep -E '^(write|read)\\(4'"
r ./sockopts
r "cd /proc/sys/net && grep -H . core/rmem_default core/rmem_max core/wmem_max ipv4/tcp_rmem ipv4/tcp_wmem"
r "cd /proc/sys/net && grep -H . core/somaxconn ipv4/tcp_max_syn_backlog ipv4/ip_local_port_range ipv4/tcp_fin_timeout"
r "cd /proc/sys/net && grep -H . ipv4/tcp_keepalive_time ipv4/tcp_keepalive_intvl ipv4/tcp_keepalive_probes"
r ./reuse restart 0
r ./reuse restart 1
r ./reuse port
rm -f nodelay sockopts reuse
