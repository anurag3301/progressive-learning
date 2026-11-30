#!/bin/sh
# Reproduces every command shown in tools01. Run on Linux (small VPS: Ubuntu 24.04,
# g++ 13.3, gdb 15.1). The GDB sessions are run with -batch so the output is
# reproducible; on screen they are shown as typed in an interactive session.
set -x
gdb --version | head -1
cat /proc/sys/kernel/core_pattern
cat /proc/sys/kernel/yama/ptrace_scope
ulimit -c

# 1. build with debug info, no optimisation; crash and get a core file
g++ -g -O0 -Wall orders.cpp -o orders
readelf -S --wide orders | grep -o '\.debug_[a-z_]*' | tr '\n' ' '; echo
ls /usr/share/gdb/auto-load/usr/lib/x86_64-linux-gnu/ | grep stdc
ulimit -c unlimited
stdbuf -oL ./orders; echo "exit status $?"
ls -t /var/lib/apport/coredump | head -1
cp "$(ls -t /var/lib/apport/coredump/core.*orders* | head -1)" core
ls -l core
file core | cut -c1-120

# 2. post-mortem: open the core, backtrace, select a frame, print
gdb -q -batch ./orders core \
    -ex 'bt' \
    -ex 'p $_siginfo._sifields._sigfault.si_addr' \
    -ex 'frame 1' -ex 'info args' -ex 'p o' -ex 'p o.note' \
    -ex 'up' -ex 'p orders[2].customer' -ex 'p orders[0]' -ex 'p spent' \
    -ex 'p orders.size()' -ex 'p spent.size()'

# 3. raw view without pretty printers
gdb -q -batch ./orders core -ex 'frame 2' -ex 'p /r spent' -ex 'p sizeof(spent)'

# 4. live: breakpoints, run, next/step/finish
gdb -q -batch ./orders \
    -ex 'break count' -ex 'run' -ex 'bt' -ex 'p o.customer' -ex 'p o.items' \
    -ex 'next' -ex 'next' -ex 'p n' -ex 'finish' -ex 'info breakpoints' \
    -ex 'delete' -ex 'break orders.cpp:25 if n == 4' -ex 'continue' -ex 'p n' -ex 'p o.customer' \
    -ex 'kill'

# 5. watchpoint: who changed g_stats.orders?
gdb -q -batch ./orders \
    -ex 'break main' -ex 'run' -ex 'watch g_stats.orders' \
    -ex 'continue' -ex 'continue' -ex 'continue' -ex 'bt' -ex 'p n' -ex 'p &g_stats.by_size[n]' -ex 'p &g_stats.orders' -ex 'x/5dw &g_stats' \
    -ex 'kill'

# 6. optimised build: variables disappear
g++ -g -O2 -Wall orders.cpp -o orders_o2
gdb -q -batch ./orders_o2 -ex 'break count' -ex 'info breakpoints' -ex 'run' -ex 'info args' -ex 'p n' -ex 'kill' 2>&1 | head -20
g++ -O0 orders.cpp -o orders_nog
gdb -q -batch ./orders_nog -ex 'break count' -ex 'run' -ex 'p o' -ex 'kill' 2>&1 | head -12

# 7. attaching needs permission (yama ptrace_scope = 1)
sleep 30 & SPID=$!
gdb -q -batch -p "$SPID" 2>&1 | head -5
kill "$SPID"

rm -f orders orders_o2 orders_nog core
