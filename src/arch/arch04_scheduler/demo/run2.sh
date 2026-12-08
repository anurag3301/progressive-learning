#!/bin/sh
# arch04: wakeup latency repeated (VPS noise check), with and without timer slack
gcc -O2 -Wall wakeup.c -o wakeup
for i in 1 2 3; do
./wakeup 0
./wakeup 0 slack
./wakeup 4 slack
./wakeup 4 +19 slack
done
rm -f wakeup
