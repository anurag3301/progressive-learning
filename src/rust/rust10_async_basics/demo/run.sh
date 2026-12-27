#!/bin/sh
# Reproduces every command shown in rust10. Run on a small VPS (Ubuntu 24.04, rustc 1.75,
# 2 vCPU Xeon E5-2680 v4). std only, no crates. Timings vary by a few milliseconds.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }

r "rustc --version"
echo '--- 1. a future does nothing until it is polled'
r "rustc -O --edition 2021 lazy.rs && ./lazy"
r "rustc --edition 2021 noawait.rs && ./noawait"

echo '--- 2. two tasks on our own executor'
r "rustc -O --edition 2021 two.rs && ./two"
r "./two seq"
r "./two block"
r "./two stuck"
r "strace -f -e trace=clone3,clock_nanosleep ./two 2>&1 | grep -vE ' ms  '"

echo '--- 3. what a future is made of'
r "rustc -O --edition 2021 size.rs && ./size"
r "rustc -O --edition 2021 cancel.rs && ./cancel"
r "rustc --edition 2021 notsend.rs"

echo '--- 4. tasks and threads (measured on a small VPS)'
r "rustc -O --edition 2021 many.rs"
r "./many tasks 300"
r "./many threads 300"
r "./many tasks 100000"

rm -f lazy noawait two size cancel notsend many
