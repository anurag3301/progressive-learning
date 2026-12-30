#!/bin/sh
# Reproduces every command shown in cpp21. Run on a small VPS (Ubuntu 24.04, g++ 13.3).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'g++ --version | head -1'

echo '--- 1. a throw, step by step'
r 'g++ -std=c++20 -O2 -Wall -Wextra unwind.cpp -o unwind'
r './unwind'

echo '--- 2. nobody catches'
r 'g++ -std=c++20 -O2 -Wall -Wextra uncaught.cpp -o uncaught'
r './uncaught; echo "exit status $?"'

echo '--- 3. the normal path, with and without exceptions'
r 'g++ -std=c++20 -O2 -c tables.cpp -o with.o'
r 'g++ -std=c++20 -O2 -fno-exceptions -c tables.cpp -o without.o'
r 'objdump -dr --no-show-raw-insn with.o'
r 'objdump -dr --no-show-raw-insn without.o'

echo '--- 4. the table'
r 'readelf -SW with.o | grep -E "except_table|eh_frame|text"'
r 'readelf --debug-dump=frames with.o'
r 'readelf --debug-dump=frames-interp with.o'
r 'g++ -std=c++20 -O2 -S tables.cpp -o - | grep -A 25 "gcc_except_table"'

echo '--- 5. what it costs'
r 'g++ -std=c++20 -O2 cost.cpp -o cost'
r './cost'

echo '--- 6. an error in the middle'
r 'g++ -std=c++20 -O2 -Wall -Wextra playlist.cpp -o playlist'
r './playlist'

rm -f unwind uncaught with.o without.o cost playlist core*
