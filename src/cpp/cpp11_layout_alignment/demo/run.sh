#!/bin/sh
# Reproduces every command shown in cpp11. Run on Linux (Ubuntu 24.04, g++ 13.3,
# gdb 15.1, x86-64). Timings are from a small, noisy VPS.
set -x
g++ --version | head -1
CXX="g++ -std=c++20 -O2 -Wall -Wextra"

# 1. sizes, alignments, offsets
$CXX -g layout.cpp -o layout && ./layout

# 2. the layout as the debugger sees it (pahole, if installed; gdb ptype /o always)
command -v pahole && pahole -C Order layout
gdb -q -batch -ex 'ptype /o struct Order' -ex 'ptype /o struct OrderSorted' ./layout

# 3. -Wpadded names every hole
$CXX -Wpadded -c layout.cpp -o /dev/null 2>&1 | grep -E 'warning' | sed 's/^layout.cpp://'

# 4. padding bytes are not part of the value
$CXX bytes.cpp -o bytes && ./bytes

# 5. packed: smaller, misaligned, and the compiler pushes back
$CXX packed.cpp -o packed && ./packed
$CXX -DBIND packed.cpp -o packed_bind 2>&1 | grep -E 'error|warning' | sed 's/^packed.cpp://'

# 6. does the smaller struct scan faster? (small VPS, noisy)
$CXX scan.cpp -o scan && ./scan

# 7. value-init zeroes padding; interference size; vptr; bit-fields
$CXX extras.cpp -o extras && ./extras

rm -f layout bytes packed packed_bind scan extras
