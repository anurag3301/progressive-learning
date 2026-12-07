#!/bin/sh
# tools02: the same profile with perf, for a machine where you may use perf
# (NOT run on the VPS: perf_event_paranoid is 4 there and the nightly has no root).
# Needs: perf (linux-tools-$(uname -r)), and Brendan Gregg's FlameGraph scripts
#   git clone https://github.com/brendangregg/FlameGraph
# Allow perf for your user until reboot (as root):  sysctl kernel.perf_event_paranoid=1
set -x
g++ -O2 -g -fno-omit-frame-pointer -o logstats logstats.cpp

# counters: task-clock, context switches, cycles, instructions, branches, ...
perf stat ./logstats 100000 slow

# sample call stacks at 999 Hz (frame pointers; --call-graph dwarf also works without them)
perf record -F 999 -g -o perf.data ./logstats 100000 slow
perf report -i perf.data --stdio --children | head -40

# flame graph: perf script -> fold the stacks -> SVG
perf script -i perf.data > out.perf
FlameGraph/stackcollapse-perf.pl out.perf > out.folded
FlameGraph/flamegraph.pl out.folded > slow.svg

rm -f logstats perf.data perf.data.old out.perf
