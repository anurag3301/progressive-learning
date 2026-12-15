#!/bin/sh
# Reproduces every command shown in rust06 (smart pointers). Run on a small VPS
# (Ubuntu 24.04, rustc 1.75, valgrind 3.22, x86-64). Two compiles fail on purpose,
# and refcell panics on purpose. Addresses vary from run to run.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }
r rustc --version
r rustc -O --edition 2021 boxes.rs -o boxes
r ./boxes
r rustc -O --edition 2021 rc.rs -o rc
r ./rc
r rustc --edition 2021 rc_mut_err.rs
r rustc -O --edition 2021 refcell.rs -o refcell
r "./refcell; echo exit status \$?"
r rustc --edition 2021 rc_thread_err.rs
r rustc -O --edition 2021 arc.rs -o arc
r ./arc
r rustc -O --edition 2021 tree.rs -o tree
r ./tree
r rustc -O --edition 2021 cycle.rs -o cycle
r ./cycle
r "valgrind --leak-check=full ./cycle 2>&1 | grep -E 'definitely|indirectly|ERROR SUMMARY' | sed 's/^==[0-9]*== //'"
r "valgrind --leak-check=full ./tree 2>&1 | grep -E 'in use at exit|ERROR SUMMARY' | sed 's/^==[0-9]*== //'"
rm -f boxes rc refcell arc tree cycle rc_mut_err rc_thread_err
