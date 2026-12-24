#!/bin/sh
# Reproduces every command shown in dsa09. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and outputs go to out/ (committed:
# the animations replay the TRACE lines in out/*.txt).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
r rustc --version
r rustc -O --edition 2021 bst.rs -o bst
r "./bst build > out/build.txt; grep -v TRACE out/build.txt"
r "./bst search > out/search.txt; grep -v TRACE out/search.txt"
r "./bst walk > out/walk.txt; grep -v TRACE out/walk.txt"
r "./bst range > out/range.txt; grep -v TRACE out/range.txt"
r "./bst remove > out/remove.txt; grep -v TRACE out/remove.txt"
r "tail -n 12 out/remove.txt"
r "./bst shape_mixed > out/shape_mixed.txt; grep -v TRACE out/shape_mixed.txt"
r "./bst shape_sorted > out/shape_sorted.txt; grep -v TRACE out/shape_sorted.txt"
r "./bst check"
r "./bst depth"
r "./bst sorted"
r "./bst time"
rm -f bst
