#!/bin/sh
# Reproduces every command shown in linux12. Run on a small VPS (Ubuntu 24.04, kernel 6.8, ext4).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'uname -r'
r 'df --output=fstype . | tail -1'
for p in timing dirty save; do r "gcc -O2 -Wall -Wextra $p.c -o $p"; done

echo '--- 1. how much is still waiting?'
r './dirty'

echo '--- 2. what does waiting cost?'
r './timing'
r './timing'
r './timing'

echo '--- 3. saving the simple way, and a crash in the middle'
r './save naive volume=5'
r 'cat settings.txt'
r './save naive volume=7 crash'
r 'wc -c settings.txt'

echo '--- 4. saving the safe way, and the same crash'
r './save safe volume=5'
r 'cat settings.txt'
r './save safe volume=7 crash'
r 'cat settings.txt'
r './save safe volume=7'
r 'cat settings.txt'

echo '--- 5. the four steps, seen by strace'
r 'strace -e trace=openat,write,fsync,rename ./save safe volume=8 2>&1 | grep -A9 settings.tmp'

rm -f timing dirty save notes.txt big.bin settings.txt settings.tmp
