#!/bin/sh
# Reproduces every command shown in cpp18. Run on a small VPS (Ubuntu 24.04,
# g++ 13.3, clang 18, x86-64). immediate, ub, init, limit and the PLAIN/KEEP
# builds fail to compile on purpose.
g++ --version | head -1

echo '--- 1. the CRC-32 table, computed by the compiler'
g++ -std=c++20 -O2 -Wall crc.cpp -o crc && ./crc 123456789 hello
python3 -c 'import zlib; print("%08x" % zlib.crc32(b"hello"))'
nm -C -S crc | grep ' table'
g++ -std=c++20 -O2 -Wall crc_rt.cpp -o crc_rt && ./crc_rt hello
nm -C -S crc_rt | grep ' table'
objdump -s -j .rodata --start-address=0x2020 --stop-address=0x2040 crc | tail -2
objdump -d --no-show-raw-insn crc | grep cbf43926

echo '--- 1b. even at -O0 the table is data, not code'
g++ -std=c++20 -O0 crc.cpp -o crc0 && nm -C -S crc0 | grep ' table'

echo '--- 2. constexpr: allowed, not required'
g++ -std=c++20 -O0 when.cpp -o when && ./when
objdump -d --no-show-raw-insn -C when | grep -A12 '<main>:' | grep -E 'call|0x12511'
clang++ -std=c++20 -O0 when.cpp -o when && ./when
objdump -d --no-show-raw-insn -C when | grep -A12 '<main>:' | grep -E 'call|0x12511|0x19'

echo '--- 3. consteval'
g++ -std=c++20 -c immediate.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -4

echo '--- 4. UB is a compile error in constant evaluation'
g++ -std=c++20 -c ub.cpp -o /dev/null 2>&1 | grep -E 'error|in .constexpr. expansion' | head -6
clang++ -std=c++20 -c ub.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -6

echo '--- 5. constinit'
g++ -std=c++20 -c init.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -4
clang++ -std=c++20 -c init.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -4

echo '--- 6. if constexpr'
g++ -std=c++20 -DPLAIN -c ifc.cpp -o /dev/null 2>&1 | grep -E 'error' | head -3
g++ -std=c++20 -O2 -Wall ifc.cpp -o ifc && ./ifc

echo '--- 7. limits'
g++ -std=c++20 -c limit.cpp -o /dev/null 2>&1 | grep -E 'error' | head -3
g++ -std=c++20 -fconstexpr-loop-limit=2000000 -c limit.cpp -o /dev/null 2>&1 | grep -E 'error' | head -3
echo "(no error with -fconstexpr-loop-limit=2000000)"

echo '--- 8. std::vector at compile time'
g++ -std=c++20 -O2 -Wall vec.cpp -o vec && ./vec; echo "exit code $?"
g++ -std=c++20 -DKEEP -c vec.cpp -o /dev/null 2>&1 | grep -E 'error' | head -2

echo '--- 9. is_constant_evaluated'
g++ -std=c++20 -O2 -Wall eval.cpp -o eval 2>&1 | grep -E 'warning'
./eval
g++ -std=c++20 -O2 -march=x86-64-v2 eval.cpp -S -o - | grep popcnt

rm -f crc crc_rt crc0 when ifc vec eval
