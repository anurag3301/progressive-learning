#!/bin/sh
# Reproduces every command shown in dsa04. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and outputs go to out/ (committed:
# the animations replay out/stack.txt, out/naive.txt and out/ring.txt).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
r rustc --version
r rustc -O --edition 2021 ring.rs -o ring
r "./ring stack > out/stack.txt; grep -v TRACE out/stack.txt"
r "./ring naive > out/naive.txt; grep -v TRACE out/naive.txt"
r "./ring ring > out/ring.txt; grep -v TRACE out/ring.txt"
r "./ring deque | tee out/deque.txt"
r "./ring counters | tee out/counters.txt"
r "NO_TRACE=1 ./ring time | tee out/time.txt"
rm -f ring
