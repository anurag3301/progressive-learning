#!/bin/sh
# Reproduces every command shown in arch02. Run on Linux (Ubuntu 24.04, gcc 13.3, valgrind 3.22).
# Timings: measured on a laptop (Intel Core Ultra 7 265H, hybrid P+E cores). Timings are
# pinned to CPU 0, which is a P core here (taskset -c 0). They vary from run to run.
set -x
gcc --version | head -1
lscpu | grep -E 'Model name|L1d|L2|L3'
(set +x; for i in 0 1 2 3; do d=/sys/devices/system/cpu/cpu0/cache/index$i; echo "L$(cat $d/level) $(cat $d/type): $(cat $d/size), $(cat $d/ways_of_associativity) ways, $(cat $d/number_of_sets) sets, $(cat $d/coherency_line_size)-byte lines"; done)
getconf LEVEL1_DCACHE_LINESIZE

# 1. row-major vs column-major sum of an N x N int matrix (gcc -O2: no loop interchange)
gcc -O2 -Wall rowcol.c -o rowcol
taskset -c 0 ./rowcol 256 1024 4096 8192
# 1b. a power-of-two row length is the worst case; one extra int fixes it
taskset -c 0 ./rowcol 1000 1024 1025
# 1c. the generated inner loop of the column sum: add $0x1000 = 4096 bytes per step
gcc -O2 -Wall cgmat.c -o cgmat
objdump -d --no-addresses --disassemble=sum_cols cgmat | grep -E 'movslq|add +\$0x1000'
# 1d. -O3 CAN interchange the loops when N is a compile-time constant
gcc -O2 -fopt-info-loop-optimized cgmat.c -o cgmat_o2 2>&1 | grep -c interchanged
gcc -O3 -fopt-info-loop-optimized cgmat.c -o cgmat_o3 2>&1 | grep interchanged

# 2. cachegrind SIMULATES a cache (here: 48 KiB 12-way L1d, 24 MiB 12-way LL); no prefetcher
for m in rows cols; do
  valgrind --tool=cachegrind --cache-sim=yes --D1=49152,12,64 --LL=25165824,12,64 --cachegrind-out-file=cg.$m ./cgmat $m 2>&1 | grep -E 'D refs|D1  misses'
  cg_annotate --show=Dr,D1mr cg.$m | grep -E "sum_(rows|cols)$"
done

# 3. stride sweep: touch every s-th int of 64 MiB (a cache line is 16 ints)
gcc -O2 -Wall stride.c -o stride
taskset -c 0 ./stride

# 4. latency by working set: pointer chasing, 4 KiB pages and then 2 MiB pages
gcc -O2 -Wall chase.c -o chase
taskset -c 0 ./chase
taskset -c 0 ./chase huge

# 5. conflict misses: K lines 4096 bytes apart all land in one L1 set
gcc -O2 -Wall conflict.c -o conflict
taskset -c 0 ./conflict

# 6. the prefetcher: same loads, sequential vs random order
gcc -O2 -Wall seqrand.c -o seqrand
taskset -c 0 ./seqrand

# 7. array of structs vs struct of arrays
gcc -O2 -Wall aos.c -o aos
taskset -c 0 ./aos

rm -f rowcol cgmat cgmat_o2 cgmat_o3 stride chase conflict seqrand aos cg.rows cg.cols
