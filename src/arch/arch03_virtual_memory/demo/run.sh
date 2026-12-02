#!/bin/sh
# Reproduces every command shown in arch03. Run on Linux (Ubuntu 24.04, gcc 13.3).
# Measured in WSL2 (kernel 6.18, AMD Ryzen 5 5600X). WSL2 is a virtual machine: a TLB
# miss there walks the guest's and the host's page tables, so timings differ on bare metal.
# Run it from a Linux filesystem (the video used a copy in /tmp/arch03): on /mnt/c (9p)
# file mappings bypass the normal page cache, and every file fault counts as major.
set -x
uname -r
grep -m1 'address sizes' /proc/cpuinfo
getconf PAGESIZE
cat /sys/kernel/mm/transparent_hugepage/enabled

# 1. where things live, and the four table indexes of each address
gcc -O2 -Wall vaddr.c -o vaddr
./vaddr

# 2. demand paging: VSZ vs RSS, minor faults on first touch (4 KiB pages, then THP)
gcc -O2 -Wall touch.c -o touch
./touch
./touch huge

# 2b. which pages are present, read from /proc/self/pagemap (PFNs need root)
gcc -O2 -Wall pagemap.c -o pagemap
./pagemap

# 3. major faults: a file mapping read with a cold and then a warm page cache
gcc -O2 -Wall major.c -o major
./major

# 4. the same counters from outside, for a whole command
/usr/bin/time -v ./touch 2>&1 | grep -E 'Maximum resident|page faults'

# 5. TLB reach: one load per page, random order, 4 KiB vs 2 MiB pages
gcc -O2 -Wall tlb.c -o tlb
./tlb

rm -f vaddr touch pagemap major tlb
