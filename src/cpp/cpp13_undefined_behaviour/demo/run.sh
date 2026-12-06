#!/bin/sh
# Reproduces every command shown in cpp13. Measured on a small VPS:
# Ubuntu 24.04, g++ 13.3, clang 18, x86-64. Output differs between compilers and versions:
# that is the point of the video.
set -x
g++ --version | head -1
clang++ --version | head -1

# 1. signed overflow in a loop
g++ -O0 loop.cpp -o loop && ./loop
g++ -O2 loop.cpp -o loop && timeout 1 ./loop | head -8
timeout 2 ./loop > /dev/null; echo "exit status $?"
g++ -O2 -S -o - loop.cpp 2>/dev/null | grep -A40 '^main:' | grep -v -e cfi -e '^\.LFB' -e endbr
clang++ -O2 loop.cpp -o loop && ./loop
g++ -O2 -fwrapv loop.cpp -o loop && ./loop

# 2. an overflow check the optimizer deletes
g++ -O0 check.cpp -o check && ./check
g++ -O2 check.cpp -o check && ./check
objdump -d --no-show-raw-insn -C check | grep -A3 '<will_overflow(int)>:'

# 3. dereference, then check for null
g++ -O2 -c nullcheck.cpp -o nullcheck.o
objdump -d --no-show-raw-insn -C nullcheck.o | grep -A3 '<read_or_default(int\*)>:'
g++ -O2 -fno-delete-null-pointer-checks -c nullcheck.cpp -o nullcheck.o
objdump -d --no-show-raw-insn -C nullcheck.o | grep -A8 '<read_or_default(int\*)>:'

# 4. one element past the end
g++ -O0 bounds.cpp -o bounds && ./bounds
g++ -O2 bounds.cpp -o bounds && ./bounds
objdump -d --no-show-raw-insn -C bounds | grep -A3 '<exists(int)>:'
clang++ -O2 bounds.cpp -o bounds && ./bounds

# 5. falling off the end of a non-void function
g++ -O0 noreturn.cpp -o noreturn; ./noreturn
g++ -O2 noreturn.cpp -o noreturn 2>/dev/null; ./noreturn
objdump -d --no-show-raw-insn -C noreturn | grep -A6 '<sign(int)>:'

# 6. lifetime: a pointer into a vector that grew
g++ -O2 lifetime.cpp -o lifetime && ./lifetime
g++ -O1 -g -fsanitize=address lifetime.cpp -o lifetime && ./lifetime 2>&1 | grep -E 'ERROR|READ|lifetime.cpp|freed by|realloc_insert|SUMMARY'

# 7. constant evaluation must reject UB
g++ -std=c++20 -c constexpr_ub.cpp -o /dev/null

# 8. UBSan
g++ -O2 -fsanitize=undefined loop.cpp -o loop && ./loop
g++ -O2 -fsanitize=undefined check.cpp -o check && ./check
g++ -O2 -fsanitize=undefined bounds.cpp -o bounds && ./bounds 2>&1 | head -2
g++ -O2 -fsanitize=undefined noreturn.cpp -o noreturn 2>/dev/null; ./noreturn
g++ -O2 -fsanitize=undefined -fno-sanitize-recover=all check.cpp -o check; ./check; echo "exit status $?"

# 9. the fixes
g++ -O2 -Wall fixed.cpp -o fixed && ./fixed

rm -f loop check nullcheck.o bounds noreturn lifetime fixed
