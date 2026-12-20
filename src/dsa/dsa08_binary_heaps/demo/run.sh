#!/bin/sh
# Reproduces every command shown in dsa08. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and outputs go to out/ (committed:
# the animations replay the TRACE lines in out/*.txt).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
r rustc --version
r rustc -O --edition 2021 heap.rs -o heap
r "./heap push > out/push.txt; grep -v TRACE out/push.txt"
r "./heap push 1 2 3 4 5 6 7 8 > out/push_sorted.txt; grep -v TRACE out/push_sorted.txt"
r "./heap heapify > out/heapify.txt; grep -v TRACE out/heapify.txt"
r "./heap pop > out/pop.txt; grep -v TRACE out/pop.txt"
r "./heap topk > out/topk.txt; grep -v TRACE out/topk.txt"
r "./heap count | tee out/count.txt"
r "./heap tasks | tee out/tasks.txt"
r "NO_TRACE=1 ./heap time | tee out/time.txt"
rm -f heap
