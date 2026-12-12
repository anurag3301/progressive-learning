#!/bin/sh
# Reproduces every command shown in net06. Run on a small VPS (Ubuntu 24.04, kernel 6.8,
# iproute2 6.1, gcc 13.3) as a normal user. The VPS's own public addresses and its
# neighbours' MACs go through mask.py first (see mask.py for the exact rules).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r "ip -V"
r "ip -br addr | python3 mask.py"
r "ip route | python3 mask.py"
r "ip rule"
r "ip route show table local dev lo"
r "ip route get 127.0.0.2"
r "ip route get 1.1.1.1 | python3 mask.py"
r "ip route get 192.0.2.1 | python3 mask.py"
r "ip neigh show dev eth0 | python3 mask.py"
r "cat /proc/sys/net/ipv4/neigh/eth0/base_reachable_time_ms /proc/sys/net/ipv4/neigh/eth0/gc_stale_time"
r "ip -d link show eth0 | grep -o 'mtu [0-9]*\\|minmtu [0-9]*\\|maxmtu [0-9]*'"
r "ip link show lo | head -1"
r "ping -c1 -W2 -M do -s 1472 1.1.1.1"
r "ping -c1 -W2 -M do -s 1473 1.1.1.1"
r "tracepath -n -m 2 1.1.1.1 | python3 mask.py"
r "cat /proc/sys/net/ipv4/ip_no_pmtu_disc /proc/sys/net/ipv4/tcp_mtu_probing"
r "gcc -O2 -Wall udp_mtu.c -o udp_mtu"
r ./udp_mtu
r "python3 lpm.py"
r "ping -6 -c1 -W2 -M do -s 1453 2606:4700:4700::1111"
rm -f udp_mtu
