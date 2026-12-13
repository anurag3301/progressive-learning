#!/bin/sh
# Reproduces every command shown in net07 on a small VPS (Ubuntu 24.04, kernel 6.8,
# GCC 13.3), as a normal user. Everything goes over the loopback interface lo:
# receivers join on 127.0.0.1 and the sender sets IP_MULTICAST_IF to 127.0.0.1, so no
# packet leaves the machine. Receivers run in the background for 2 seconds; lines from
# two receivers can interleave in any order. IGMP capture needs root and was not run.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r "gcc --version | head -1"
r uname -r
r gcc -O2 -Wall mcast.c -o mcast

# 1. what a fresh UDP socket starts with
r ./mcast defaults

# 2. one sender, two receivers in the same group
r "./mcast recv A 239.1.2.3 5007 & ./mcast recv B 239.1.2.3 5007 & sleep 0.3; ./mcast send 239.1.2.3 5007 3; wait"

# 3. what the kernel records while two sockets are joined
r "./mcast recv A 239.1.2.3 5007 >/dev/null & ./mcast recv B 239.1.2.3 5007 >/dev/null & sleep 0.3; ip maddr show dev lo; wait"
r "./mcast recv A 239.1.2.3 5007 >/dev/null & sleep 0.3; awk '/^[0-9]/ { p = (\$2 == \"lo\") } p' /proc/net/igmp; wait"
r "sysctl net.ipv4.igmp_max_memberships net.ipv4.conf.all.force_igmp_version"
r ./mcast many

# 4. IP_MULTICAST_LOOP=0 on lo
r "./mcast recv A 239.1.2.3 5007 & sleep 0.3; ./mcast send 239.1.2.3 5007 2 0; wait"

# 5. two groups on one port: IP_MULTICAST_ALL
r "./mcast recv A 239.1.1.1 5008 any & ./mcast recv B 239.2.2.2 5008 any & sleep 0.3; ./mcast send 239.1.1.1 5008 1; wait"
r "./mcast recv A 239.1.1.1 5008 any 0 & ./mcast recv B 239.2.2.2 5008 any 0 & sleep 0.3; ./mcast send 239.1.1.1 5008 1; wait"
r "./mcast recv A 239.1.1.1 5008 group & ./mcast recv B 239.2.2.2 5008 group & sleep 0.3; ./mcast send 239.1.1.1 5008 1; wait"

# 6. broadcast: SO_BROADCAST, and the broadcast route on lo
r "ip route show table local dev lo"
r "./mcast brecv A 5009 & ./mcast brecv B 5009 & sleep 0.3; ./mcast bsend 127.255.255.255 5009 0; ./mcast bsend 127.255.255.255 5009 1; wait"

# 7. compare: unicast to a port two sockets share
r "./mcast brecv A 5010 & ./mcast brecv B 5010 & sleep 0.3; ./mcast bsend 127.0.0.1 5010 0; wait"
rm -f mcast
