#!/bin/sh
# Reproduces every command shown in cpp16. Run on a small VPS (Ubuntu 24.04,
# g++ 13.3, binutils nm, x86-64). Each failing compile is expected to fail.
g++ --version | head -1

echo '--- 1. instantiations as symbols'
g++ -std=c++20 -O0 -c inst.cpp -o inst.o
nm -C inst.o | grep ' W ' | grep -E 'max_of|Box' | sort -k3
nm inst.o | grep max_of
g++ -std=c++20 -O0 inst.o -o inst && ./inst
echo '--- at -O2:'
g++ -std=c++20 -O2 -c inst.cpp -o inst.o && nm -C inst.o | grep -E 'max_of|Box' | cut -c1-90

echo '--- 2. members are instantiated only when used'
g++ -std=c++20 lazy.cpp -o lazy && ./lazy && echo "lazy: compiled and ran"
g++ -std=c++20 -DCALL_TWICE lazy.cpp -o lazy 2>&1 | grep -E 'In instantiation|error|required from' | head -4

echo '--- 3. the same instantiation in two translation units'
g++ -std=c++20 -O0 -c tu_a.cpp && g++ -std=c++20 -O0 -c tu_b.cpp
nm -C tu_a.o | grep max_of
nm -C tu_b.o | grep max_of
g++ tu_a.o tu_b.o -o tu && nm -C tu | grep max_of && ./tu
readelf -SW tu_a.o | grep -E 'group|max_of' | head -3
g++ -std=c++20 -O0 -DEXTERN -c tu_b.cpp && nm -C tu_b.o | grep max_of

echo '--- 4. a template defined in a .cpp file'
g++ -std=c++20 split.cpp use_split.cpp -o split 2>&1 | grep -E 'undefined|error' | head -2
nm -C split.o 2>/dev/null; g++ -std=c++20 -c split.cpp && echo "split.o symbols: [$(nm -C split.o)]"
g++ -std=c++20 -DEXPLICIT split.cpp use_split.cpp -o split && ./split
g++ -std=c++20 -DEXPLICIT -c split.cpp && nm -C split.o

echo '--- 5. specializations'
g++ -std=c++20 -O2 -Wall spec.cpp -o spec && ./spec

echo '--- 6. deduction must agree'
g++ -std=c++20 deduce.cpp 2>&1 | grep -E 'error|note' | head -4

echo '--- 7. two-phase lookup'
for c in 1 2 3; do
    echo "--- case $c"
    g++ -std=c++20 -DCASE=$c -c twophase.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -3
done
g++ -std=c++20 -DCASE=4 twophase.cpp -o twophase && ./twophase && echo "case 4 (fixed): compiles and runs"
clang++ -std=c++20 -DCASE=3 -c twophase.cpp -o /dev/null 2>&1 | grep error | head -2

rm -f inst inst.o lazy tu tu_a.o tu_b.o split split.o spec twophase
