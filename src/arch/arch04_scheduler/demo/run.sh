#!/bin/sh
# Reproduces every command shown in arch04. Run on a small VPS (Ubuntu 24.04,
# kernel 6.8, 2 vCPU Xeon E5-2680 v4, gcc 13.3). Timings are noisy on a VPS.
# The nightly job that ran this is started at nice 10; every demo works relative
# to the nice value it inherits (unprivileged users may only raise nice).
CC="gcc -O2 -Wall"
uname -r
nproc
cat /proc/sys/kernel/sched_autogroup_enabled
cat /proc/self/autogroup

echo '--- 1. a thread as the scheduler sees it'
sh -c 'cat /proc/$$/sched' | grep -E '^sh|vruntime|sum_exec|nr_.*switches|load.weight|^policy|^prio'

echo '--- 2. policy and affinity (what chrt and taskset call)'
$CC policy.c -o policy && ./policy

echo '--- 3. CPU share by nice level, all on CPU 0, 3 s each'
$CC share.c -o share
./share 3 +0 +0
./share 3 +0 +1
./share 3 +0 +5
./share 3 +0 +0 +5
./share 3 +0 idle

echo '--- 4. context switch cost: pipe ping-pong'
$CC pingpong.c -o pingpong
./pingpong same
./pingpong split

echo '--- 5. wakeup latency of a sleeper'
$CC wakeup.c -o wakeup
./wakeup 0
./wakeup 0 slack
./wakeup 4 slack
./wakeup 4 +19 slack

echo '--- 6. three hogs, two CPUs'
$CC migrate.c -o migrate && ./migrate

rm -f policy share pingpong wakeup migrate
