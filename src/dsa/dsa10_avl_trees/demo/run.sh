#!/bin/sh
# Reproduces every command shown in dsa10. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and outputs go to out/ (committed:
# the animations replay the TRACE lines in out/*.txt).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
r rustc --version
r rustc -O --edition 2021 avl.rs -o avl
for m in ll rr bug lr rl rotate double seq seq_plain remove; do
    r "./avl $m > out/$m.txt; grep -v TRACE out/$m.txt"
done
r "grep -c '\"rot\"' out/seq.txt"
r "tail -n 8 out/lr.txt"
r "./avl limit"
r "./avl test"
r "./avl scale"
r "./avl sorted"
r "./avl time"
rm -f avl
