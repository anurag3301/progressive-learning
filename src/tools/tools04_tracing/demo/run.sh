#!/bin/sh
# Reproduces every command shown in tools04. Run on a small VPS (Ubuntu 24.04,
# kernel 6.8, gcc 13.3, strace 6.8, ltrace 0.7.3, bpftrace 0.20.2) as a normal user:
# no root, so the bpftrace and ftrace lines only show what an unprivileged user gets.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
i=1; while [ $i -le 200 ]; do printf 'option_%03d = on\n' $i; i=$((i+1)); done > app.conf
r "strace -V | head -1; ltrace -V | head -1; bpftrace --version; uname -r"
r gcc -O2 -Wall app.c -o app
r ./app slow
r "strace -c ./app slow"
r "strace -e trace=openat,read ./app slow 2>&1 | head -12"
r "strace -c -e trace=read ./app fast"
r "strace -Z ./app fast"
r "strace -T -y -e trace=read ./app fast"
r "strace -k -e trace=openat ./app fast 2>&1 | tail -9"
r "strace -f -e trace=execve,openat -o tree.txt sh -c 'cat app.conf | wc -l'; grep -E 'execve|app.conf' tree.txt"
r "ltrace -c ./app fast"
r "ltrace -e fdopen+fgetc ./app fast 2>&1 | head -4"
r "./app loop 200000"
r "strace -o /dev/null -e trace=openat ./app loop 20000"
r "strace -o /dev/null --seccomp-bpf -e trace=openat ./app loop 20000"
r "strace -f -o /dev/null --seccomp-bpf -e trace=openat ./app loop 200000"
r "ltrace -o /dev/null ./app loop 2000"
r "./app wait & sleep 0.3; strace -p \$!; wait"
r "cat /proc/sys/kernel/yama/ptrace_scope"
r "ls /sys/kernel/tracing"
r "bpftrace -e 'tracepoint:syscalls:sys_enter_openat { printf(\"%s %s\\\\n\", comm, str(args.filename)); }'"
r "cat /proc/sys/kernel/unprivileged_bpf_disabled"
rm -f app tree.txt app.conf
