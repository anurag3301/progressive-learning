#!/bin/sh
# Reproduces every command shown in dsa02. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces and outputs go to out/ (committed:
# the animations replay out/trace.txt). badref.rs fails to compile on purpose.
mkdir -p out
rustc --version
rustc -O --edition 2021 myvec.rs -o myvec 2>&1
./myvec trace > out/trace.txt
tail -1 out/trace.txt
./myvec cost | tee out/cost.txt
NO_TRACE=1 ./myvec time | tee out/time.txt
rustc -O --edition 2021 stdvec.rs -o stdvec 2>&1
./stdvec | tee out/stdvec.txt
strace -e trace=mremap ./stdvec 2>&1 >/dev/null | tail -4 | tee out/strace.txt
rustc --edition 2021 badref.rs -o badref 2>&1 | head -12 | tee out/badref.txt
rm -f myvec stdvec badref
