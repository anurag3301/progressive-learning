#!/bin/sh
# Reproduces every command shown in net01. Run on Linux (Ubuntu 24.04, gcc 13.3,
# strace 6.8, iproute2 ss). Everything stays on the loopback interface.
set -x
gcc --version | head -1
CC="gcc -O2 -Wall -Wextra"
$CC echo_server.c -o echo_server && $CC echo_client.c -o echo_client
$CC byteorder.c -o byteorder && $CC resolve.c -o resolve

# 0. byte order, name resolution, kernel limits
./byteorder
./resolve localhost
cat /proc/sys/net/ipv4/ip_local_port_range /proc/sys/net/core/somaxconn /proc/sys/net/ipv4/ip_unprivileged_port_start

# 1. one server, two clients, one after the other
./echo_server 5555 2 & sleep 0.3
./echo_client 5555 "hello, " "socket"
./echo_client 5555 "second client"
wait

# 2. the sockets as the kernel sees them, while a client is connected
./echo_server 5556 1 & sleep 0.3
HOLD=1 ./echo_client 5556 "hi" & sleep 0.4
ss -tan '( sport = :5556 or dport = :5556 )'
wait

# 3. the system calls, server and client
strace -o server.strace -e trace=socket,setsockopt,bind,listen,accept,read,write,close ./echo_server 5557 1 > /dev/null & sleep 0.5
strace -o client.strace -e trace=socket,connect,getsockname,write,shutdown,read,close ./echo_client 5557 "ping" > /dev/null
wait
sed -n '/socket(/,$p' server.strace | grep -v 'write(1,'
sed -n '/socket(/,$p' client.strace | grep -v 'write(1,'

# 4. a byte stream: three writes, one read
./echo_server 5558 1 slow & sleep 0.3
./echo_client 5558 "one " "two " "three"
wait

# 5. errors
./echo_client 5559 "nobody home"
./echo_server 5560 1 & sleep 0.3
./echo_server 5560 1
./echo_client 5560 "x" > /dev/null
wait
./echo_server 80 1

# sources quoted in the video
zcat /usr/share/man/man2/listen.2.gz | grep -n -B3 -A6 'somaxconn' | head -24
zcat /usr/share/man/man2/listen.2.gz | grep -n -B4 -A4 'established' | head -20
zcat /usr/share/man/man2/accept.2.gz | grep -n -B1 -A6 'extracts the first connection request' | head -10

rm -f echo_server echo_client byteorder resolve server.strace client.strace
