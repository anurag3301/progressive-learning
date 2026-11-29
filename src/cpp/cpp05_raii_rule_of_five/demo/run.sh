#!/bin/sh
# Every command shown in cpp05 (WSL2 Ubuntu 24.04, g++ 13.3, strace 6.8).
# strace output is cut to start at the program's own first open (sed), and the
# program's stdout goes to /dev/null there because it was shown just before.
set -x
g++ --version | head -1
CXX="g++ -std=c++20 -O0 -g -Wall -Wextra"

# 1. what the compiler declares
$CXX traits.cpp -o traits && ./traits
$CXX -DTRY_COPY traits.cpp -o traits_err 2>&1 | grep -E 'error|note' | head -6
$CXX -Wdeprecated-copy-dtor -c traits.cpp -o /dev/null 2>&1 | grep -E 'warning|note' | head -4

# 2. destructor only: double close
$CXX fd_naive.cpp -o fd_naive && ./fd_naive
strace -e trace=openat,close ./fd_naive 2>&1 >/dev/null | sed -n '/dev\/null/,$p'
./fd_naive reuse
strace -e trace=openat,close,read ./fd_naive reuse 2>&1 >/dev/null | sed -n '/dev\/null/,$p'

# 3. rule of three
$CXX fd_three.cpp -o fd_three && ./fd_three
strace -e trace=openat,dup,close ./fd_three 2>&1 >/dev/null | sed -n '/dev\/null/,$p'

# 4. rule of five, with and without noexcept moves
$CXX fd_five.cpp -o fd_five && ./fd_five
strace -e trace=openat,dup,close ./fd_five 2>&1 >/dev/null | sed -n '/dev\/null/,$p'
$CXX -DMOVE_NOEXCEPT= fd_five.cpp -o fd_five_throwing && ./fd_five_throwing
strace -e trace=openat,dup,close ./fd_five_throwing 2>&1 >/dev/null | sed -n '/dev\/null/,$p'

# 5. rule of zero
$CXX fd_zero.cpp -o fd_zero && ./fd_zero
strace -e trace=openat,close ./fd_zero 2>&1 >/dev/null | sed -n '/dev\/null/,$p'
$CXX -DTRY_COPY fd_zero.cpp -o fd_zero_err 2>&1 | grep -E 'error|note' | head -6

rm -f traits traits_err fd_naive fd_three fd_five fd_five_throwing fd_zero fd_zero_err
