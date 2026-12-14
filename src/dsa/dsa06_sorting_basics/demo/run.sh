#!/bin/sh
# Reproduces every command shown in dsa06. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and outputs go to out/ (committed:
# the animations replay the TRACE lines in out/ins*.txt and out/merge*.txt).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
r rustc --version
r rustc -O --edition 2021 sort.rs -o sort
r "./sort ins > out/ins.txt; grep -v TRACE out/ins.txt"
r "./sort merge > out/merge.txt; grep -v TRACE out/merge.txt"
r "./sort ins 8 7 6 5 4 3 2 1 > out/ins_rev.txt; grep -v TRACE out/ins_rev.txt"
r "./sort ins 1 2 3 5 4 6 7 8 > out/ins_near.txt; grep -v TRACE out/ins_near.txt"
r "./sort ins 12 3 10 1 8 5 11 2 9 6 4 7 > out/ins12.txt; grep -v TRACE out/ins12.txt"
r "./sort merge 12 3 10 1 8 5 11 2 9 6 4 7 > out/merge12.txt; grep -v TRACE out/merge12.txt"
r "grep -c '\"op\":\"cmp\"' out/ins.txt out/merge.txt out/ins12.txt out/merge12.txt"
r "./sort stable | tee out/stable.txt"
r "./sort count | tee out/count.txt"
r "NO_TRACE=1 ./sort time | tee out/time.txt"
rm -f sort
