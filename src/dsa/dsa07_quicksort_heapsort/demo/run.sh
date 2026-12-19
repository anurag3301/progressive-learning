#!/bin/sh
# Reproduces every command shown in dsa07. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and outputs go to out/ (committed:
# the animations replay the TRACE lines in out/*.txt).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
r rustc --version
r rustc -O --edition 2021 sort2.rs -o sort2
r "./sort2 quick > out/quick.txt; grep -v TRACE out/quick.txt"
r "./sort2 quick 1 2 3 4 5 6 7 8 > out/quick_sorted.txt; grep -v TRACE out/quick_sorted.txt"
r "./sort2 med3 1 2 3 4 5 6 7 8 > out/med3_sorted.txt; grep -v TRACE out/med3_sorted.txt"
r "./sort2 heap > out/heap.txt; grep -v TRACE out/heap.txt"
r "./sort2 count | tee out/count.txt"
r "./sort2 stable | tee out/stable.txt"
r "NO_TRACE=1 ./sort2 time | tee out/time.txt"
rm -f sort2
