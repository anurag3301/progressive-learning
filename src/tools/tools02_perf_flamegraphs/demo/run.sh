#!/bin/sh
# Reproduces every command shown in tools02 on the small VPS (Ubuntu 24.04, kernel 6.8,
# GCC 13.3, valgrind 3.22). perf is installed but this user may not use it (see step 1);
# run_perf.sh has the perf commands for a machine where you may.
# The folded stacks in out/ drive the flame graphs in the video (committed).
set -x
mkdir -p out
g++ --version | head -1

# 1. perf here: installed, but perf_event_paranoid forbids it without root
perf --version
cat /proc/sys/kernel/perf_event_paranoid
perf stat -e task-clock true 2>&1 | head -3

# 2. build: optimized, with symbols, exported for backtrace_symbols (-rdynamic)
g++ -O2 -g -fno-omit-frame-pointer -rdynamic -o logstats logstats.cpp
gcc -O2 -shared -fPIC -o libsampler.so sampler.c

# 3. how slow is it?
./logstats 100000 slow

# 4. sample it: 1000 samples per CPU second, one stack each
LD_PRELOAD=./libsampler.so SAMPLER_OUT=out/samples_slow.txt ./logstats 100000 slow
python3 fold.py out/samples_slow.txt out/slow.folded
head -3 out/slow.folded

# 5. exact counts instead of samples: callgrind (instrumentation, much slower)
valgrind --tool=callgrind --callgrind-out-file=cg.out ./logstats 20000 slow 2>&1 | grep -E "refs|lines"
callgrind_annotate cg.out 2>/dev/null | grep -E "PROGRAM TOTALS|count_unique|parse|memcmp|find" | head -6

# 6. the fix: unordered_set instead of vector + std::find, then measure and sample again
./logstats 100000 fast
LD_PRELOAD=./libsampler.so SAMPLER_OUT=out/samples_fast.txt ./logstats 100000 fast
python3 fold.py out/samples_fast.txt out/fast.folded

rm -f logstats libsampler.so cg.out out/samples_slow.txt out/samples_fast.txt
