#!/bin/sh
# Reproduces every command shown in crypto11. Run on a small VPS (Ubuntu 24.04, gcc 13.3).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'gcc --version | head -1'

echo '--- 1. how long does a compare take?'
r 'gcc -O2 -Wall -Wextra timing.c -o timing'
r './timing'
r './timing'

echo '--- 2. let the clock spell the secret'
r 'gcc -O2 -Wall -Wextra guess.c -o guess'
r './guess'

echo '--- 3. what the compiler made of it'
r 'objdump -d --no-show-raw-insn --no-addresses --disassemble=same_early timing | grep -A 30 "<same_early>:"'
r 'objdump -d --no-show-raw-insn --no-addresses --disassemble=same_steady timing | grep -A 40 "<same_steady>:"'

echo '--- 4. the one to use'
r 'python3 library.py'

rm -f timing guess
