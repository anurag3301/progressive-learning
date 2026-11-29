#!/bin/sh
# Reproduces every command shown in arch01. Run on Linux (Ubuntu 24.04, gcc 13.3).
# Timings: measured on a small VPS (2 vCPU Xeon E5-2680 v4); they vary run to run.
set -x
lscpu | grep -E 'Model name|^CPU\(s\)|L1d|L1i|L2|L3'
gcc --version | head -1

# 1. plain -O2: gcc turns the if into a conditional move (no branch)
gcc -O2 -o branch_cmov branch.c
./branch_cmov unsorted
./branch_cmov sorted
objdump -d --no-addresses --disassemble=sum_big branch_cmov | grep -v '^$' | tail -n +5 | head -n -1

# 2. -O2 with if-conversion turned off: a real conditional jump in the loop
gcc -O2 -fno-if-conversion -fno-if-conversion2 -o branch_jump branch.c
objdump -d --no-addresses --disassemble=sum_big branch_jump | grep -v '^$' | tail -n +5 | head -n -1
./branch_jump unsorted
./branch_jump sorted
./branch_jump unsorted
./branch_jump sorted

# 3. count the mispredictions inside sum_big (cachegrind simulates a simple predictor; 100 reps)
#    columns: Ir (instructions) Bc (cond. branches) Bcm (cond. mispredicted) Bi Bim (indirect)
for m in unsorted sorted; do
  valgrind --tool=cachegrind --cache-sim=no --branch-sim=yes --cachegrind-out-file=cg.$m ./branch_jump $m 100 >/dev/null 2>&1
  echo "== $m"; cg_annotate cg.$m | grep -E ' sum_big$'
done
rm -f cg.unsorted cg.sorted

# 4. -O3: the loop is vectorised, again no branch per element
gcc -O3 -o branch_O3 branch.c
./branch_O3 unsorted
./branch_O3 sorted
objdump -d --no-addresses --disassemble=sum_big branch_O3 | grep -E 'pcmpgtd|pand|paddq' | head -4

# 5. instruction-level parallelism: one dependency chain vs four
gcc -O2 -fno-tree-vectorize -o ilp ilp.c
./ilp
./ilp
objdump -d --no-addresses --disassemble=sum4 ilp | grep -E 'addsd'
gcc -O2 -o ilp_vec ilp.c
./ilp_vec
objdump -d --no-addresses --disassemble=sum4 ilp_vec | grep -E 'addpd'

rm -f branch_cmov branch_jump branch_O3 ilp ilp_vec
