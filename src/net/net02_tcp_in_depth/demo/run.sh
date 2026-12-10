#!/bin/sh
# Reproduces every command shown in net02. Run on Linux (Ubuntu 24.04, kernel 6.8,
# gcc 13.3, iproute2 ss). Everything stays on loopback; nothing needs root.
# (A packet capture would need root: sudo tcpdump -i lo -nn 'tcp port 6001'.)
set -x
uname -r
CC="gcc -O2 -Wall -Wextra"
for p in handshake backlog flow timewait reset; do $CC $p.c -o $p || exit 1; done

# kernel settings quoted in the video
for f in tcp_syn_retries tcp_synack_retries tcp_fin_timeout tcp_window_scaling \
         tcp_sack tcp_timestamps tcp_congestion_control tcp_rmem tcp_wmem \
         tcp_abort_on_overflow tcp_max_syn_backlog tcp_tw_reuse; do
    printf '%s = ' $f; cat /proc/sys/net/ipv4/$f
done

# 1. the handshake's results, data, and an orderly close
./handshake
# 2. handshakes completed by the kernel, with nobody calling accept
./backlog
# 3. flow control: a reader that does not read
./flow
# 4. TIME_WAIT, then restarting the server
./timewait
./timewait reuse
# 5. an abortive close
./reset

rm -f handshake backlog flow timewait reset
