#!/bin/sh
# Reproduces every command shown in rust09. Run on a small VPS (Ubuntu 24.04, rustc 1.75,
# x86-64, 2 vCPU Xeon E5-2680 v4). Timings vary from run to run.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r rustc --version
r rustc -O --edition 2021 lazy.rs
r ./lazy
r rustc -O --edition 2021 by_hand.rs
r ./by_hand
r rustc -O --edition 2021 closures.rs
r ./closures
r rustc --edition 2021 bad_once.rs
r rustc --edition 2021 bad_thread.rs
r rustc -O --edition 2021 collect.rs
r ./collect
r rustc -O --edition 2021 --crate-type=lib --emit=asm sums.rs
r python3 asm.py sums.s stats
r python3 asm.py sums.s show dot_index
r rustc -O --edition 2021 bench.rs
r ./bench
r rustc -O -C target-cpu=x86-64-v3 --edition 2021 bench.rs -o bench_v3
r ./bench_v3
r "objdump -d --disassemble=dot_index bench_v3 | grep -c ymm"
r "objdump -d --disassemble=dot_zip bench_v3 | grep -c ymm"
r "objdump -d --no-show-raw-insn --disassemble=dot_index bench_v3 | grep -E -m6 'test|cmp|ja|je|vpmulld'"
r rustc --edition 2021 bench.rs -o bench_debug
r ./bench_debug
rm -f lazy by_hand closures collect bench bench_v3 bench_debug sums.s
