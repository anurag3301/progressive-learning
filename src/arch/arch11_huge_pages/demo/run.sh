#!/bin/sh
# Reproduces every command shown in arch11. Run on a small VPS (Ubuntu 24.04, kernel 6.8,
# gcc 13.3, 2 vCPU Xeon E5-2680 v4, 653 MB RAM). A virtual machine: timings are noisy.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }

echo '--- 1. what does this machine offer?'
r 'getconf PAGESIZE'
r 'cat /sys/kernel/mm/transparent_hugepage/enabled'
r 'cat /sys/kernel/mm/transparent_hugepage/defrag'
r 'cat /sys/kernel/mm/transparent_hugepage/hpage_pmd_size'
r "lscpu | grep -E 'Model name|Hypervisor|L[123]'"

echo '--- 2. one stop per page, with small pages and with huge pages'
r 'gcc -O2 -Wall -Wextra walk.c -o walk'
r './walk 16 small'
r './walk 16 huge'
r 'for i in 1 2 3; do ./walk 16 small; ./walk 16 huge; done'

echo '--- 3. from little memory to more'
r 'for mb in 1 4 8 16; do ./walk $mb small; done'
r 'for mb in 2 4 8 16; do ./walk $mb huge; done'

echo '--- 4. asking is not getting'
r './walk 128 small all'
r './walk 128 huge all'

rm -f walk
