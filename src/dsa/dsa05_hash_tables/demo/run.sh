#!/bin/sh
# Reproduces every command shown in dsa05. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and outputs go to out/ (committed:
# the animations replay out/probe.txt).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
r rustc --version
r rustc -O --edition 2021 hash.rs -o hash
r "./hash probe > out/probe.txt; grep -v TRACE out/probe.txt"
r "./hash load | tee out/load.txt"
r "./hash badhash | tee out/badhash.txt"
r "./hash std | tee out/std.txt"
r "./hash std | tail -2"
r "NO_TRACE=1 ./hash time | tee out/time.txt"
rm -f hash
