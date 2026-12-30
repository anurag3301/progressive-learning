#!/bin/sh
# Reproduces every command shown in dsa11. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, 2 vCPU Xeon E5-2680 v4). Traces go to out/ (committed: the
# animations replay the TRACE lines in out/*.txt).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
mkdir -p out
r rustc --version
r rustc -O --edition 2021 rb.rs -o rb
for m in uncle line bend seq; do
    r "./rb $m > out/$m.txt; grep -v TRACE out/$m.txt"
done
r "cat out/uncle.txt"
r "tail -n 7 out/bend.txt"
r "./rb test"
r "./rb scale"
echo '--- the AVL tree of dsa10, same numbers, same machine'
r rustc -O --edition 2021 ../../dsa10_avl_trees/demo/avl.rs -o avl
r "./avl scale"
echo '--- who else uses one? (the comment in the C++ library)'
r "grep -n -m 3 -i 'red-black' /usr/include/c++/13/bits/stl_tree.h"
rm -f rb avl
