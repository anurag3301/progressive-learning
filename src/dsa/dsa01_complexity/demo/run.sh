#!/bin/sh
# Reproduces every command shown in dsa01. Run on Linux (small VPS, Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and timings go to out/ (committed:
# the traces drive the animation, the timings are quoted in the video).
set -x
rustc --version
mkdir -p out
rustc -O --edition 2021 search.rs -o search
./search trace linear 71 > out/linear.txt
./search trace binary 71 > out/binary.txt
./search trace binary 50 > out/binary_miss.txt
tail -1 out/linear.txt
tail -1 out/binary.txt
tail -1 out/binary_miss.txt
./search count | tee out/count.txt
NO_TRACE=1 ./search bench | tee out/bench.txt
NO_TRACE=1 ./search build | tee out/build.txt
rm -f search
