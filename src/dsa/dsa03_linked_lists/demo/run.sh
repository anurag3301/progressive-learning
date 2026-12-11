#!/bin/sh
# Reproduces every command shown in dsa03. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and outputs go to out/ (committed:
# the animations replay out/trace.txt). doubly.rs fails to compile on purpose,
# and naive_drop overflows its stack on purpose.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
r rustc --version
r rustc -O --edition 2021 list.rs -o list
r "./list trace > out/trace.txt; grep -v TRACE out/trace.txt"
r "./list mem | tee out/mem.txt"
r "NO_TRACE=1 ./list time | tee out/time.txt"
r rustc -O --edition 2021 naive_drop.rs -o naive_drop
r "./naive_drop 1000 | tee out/naive_1000.txt"
r "./naive_drop 100000 2>&1 | tee out/naive_100000.txt"
r "./list deep 100000 | tee out/deep.txt"
r "rustc --edition 2021 doubly.rs -o doubly 2>&1 | head -14 | tee out/doubly.txt"
rm -f list naive_drop doubly
