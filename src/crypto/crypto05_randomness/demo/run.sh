#!/bin/sh
# Reproduces every command shown in crypto05. Run on a small VPS (Ubuntu 24.04,
# kernel 6.8, gcc/g++ 13.3, glibc 2.39, Python 3.12, x86-64). Outputs are random by design.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }

r uname -r
r gcc --version \| head -1
r ldd --version \| head -1
r python3 --version

echo '--- 1. rand() seeded with the time'
r gcc -O2 -Wall token.c -o token
r gcc -O2 -Wall crack.c -o crack
r "./token | tee tokens.txt"
r "./crack \$(sed -n 's/.*alice: //p' tokens.txt)"
r ./crack 00000000000000000000000000000000

echo '--- 2. glibc rand() predicts itself'
r gcc -O2 -Wall glibc_next.c -o glibc_next
r ./glibc_next

echo '--- 3. clone std::mt19937 from 624 outputs'
r g++ -std=c++20 -O2 -Wall mt_predict.cpp -o mt_predict
r ./mt_predict
r python3 mt_predict.py

echo '--- 4. the kernel CSPRNG'
r gcc -O2 -Wall getrandom.c -o getrandom
r ./getrandom
r strace -e trace=getrandom ./getrandom
r "head -c 16 /dev/urandom | od -An -tx1"
r cat /proc/sys/kernel/random/entropy_avail /proc/sys/kernel/random/poolsize
r "grep -o -w -E 'rdrand|rdseed' /proc/cpuinfo | sort | uniq -c"
r g++ -std=c++20 -O2 -Wall rd.cpp -o rd
r ./rd
r "strace -f -e trace=getrandom,openat ./rd 2>&1 | grep -v -E 'ld.so|/lib/'"
r "strace -f -e trace=getrandom,openat ./rd /dev/urandom 2>&1 | grep -v -E 'ld.so|/lib/'"
r "strace -e trace=getrandom python3 -c 'import secrets; print(secrets.token_hex(16))' 2>&1 | tail -3"

echo '--- 5. modulo bias'
r gcc -O2 -Wall bias.c -o bias
r ./bias

echo '--- 6. speed (measured on a small VPS; varies between runs)'
r g++ -std=c++20 -O2 -Wall speed.cpp -o speed
r ./speed
r ./speed

rm -f token crack glibc_next mt_predict getrandom rd bias speed tokens.txt
