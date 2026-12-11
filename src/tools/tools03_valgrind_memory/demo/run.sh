#!/bin/sh
# Reproduces every command shown in tools03 on a small VPS (Ubuntu 24.04, kernel 6.8,
# GCC 13.3, clang 18, valgrind 3.22). Several commands fail or report errors on purpose.
# Valgrind prefixes its lines with ==PID==; the PIDs differ on every run.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
export DEBUGINFOD_URLS=
mkdir -p out
r "gcc --version | head -1"
r "clang --version | head -1"
r valgrind --version

# 1. two bugs that a normal run does not show
r gcc -g -O0 -Wall inventory.c -o inventory
r ./inventory

# 2. memcheck finds both
r valgrind --leak-check=full ./inventory
r gcc -g -O0 -Wall inventory_fixed.c -o inventory_fixed
r valgrind --leak-check=full ./inventory_fixed

# 3. AddressSanitizer: stops at the first error; with recovery it reports both
r gcc -g -O0 -fsanitize=address inventory.c -o inventory_asan
r ./inventory_asan
r gcc -g -O0 -fsanitize=address -fsanitize-recover=address inventory.c -o inventory_asan2
r ASAN_OPTIONS=halt_on_error=0 ./inventory_asan2

# 4. uninitialised memory: memcheck and MSan see it, ASan does not
r gcc -g -O0 uninit.c -o uninit
r valgrind ./uninit
r gcc -g -O0 -fsanitize=address uninit.c -o uninit_asan
r ./uninit_asan
r clang -g -O0 -fsanitize=memory -fsanitize-memory-track-origins uninit.c -o uninit_msan
r ./uninit_msan

# 5. a stack array overrun: ASan sees it, memcheck does not
r gcc -g -O0 stack.c -o stack
r valgrind ./stack
r gcc -g -O0 -fsanitize=address stack.c -o stack_asan
r ./stack_asan

# 6. massif: where does the memory go over time?
r gcc -g -O0 cache.c -o cache
r valgrind --tool=massif --massif-out-file=massif.out ./cache
r "ms_print massif.out > out/ms_print.txt; head -36 out/ms_print.txt"
r 'P=$(grep -o "[0-9]* (peak)" out/ms_print.txt | cut -d" " -f1); sed -n "/^ *$P  /,/^\$/p" out/ms_print.txt'

# 7. the price: the same work natively, with ASan, under memcheck
r gcc -O2 work.c -o work
r "./work; ./work; ./work"
r gcc -O2 -fsanitize=address work.c -o work_asan
r "./work_asan; ./work_asan; ./work_asan"
r "valgrind -q ./work; valgrind -q ./work; valgrind -q ./work"

rm -f inventory inventory_fixed inventory_asan inventory_asan2 uninit uninit_asan uninit_msan \
      stack stack_asan cache massif.out work work_asan
