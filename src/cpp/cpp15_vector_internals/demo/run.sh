#!/bin/sh
# Reproduces every command shown in cpp15. Run on a small VPS (Ubuntu 24.04,
# g++ 13.3, libstdc++ 13, x86-64). Addresses and timings differ per run.
set -x
g++ --version | head -1

# 1. what a vector object is
g++ -std=c++20 -O2 -Wall layout.cpp -o layout && ./layout

# 2. growth: capacities and addresses
g++ -std=c++20 -O2 -Wall grow.cpp -o grow && ./grow
./grow 1000000

# 3. invalidation (part 1 is UB on purpose)
g++ -std=c++20 -O2 -Wall invalid.cpp -o invalid && ./invalid
./invalid x
g++ -std=c++20 -O1 -g -fsanitize=address invalid.cpp -o invalid_asan && ./invalid_asan 2>&1 | head -14

# 4. reserve, resize, clear, shrink_to_fit, the reserve-in-a-loop trap
g++ -std=c++20 -O2 -Wall reserve.cpp -o reserve && ./reserve
g++ -std=c++20 -O2 -Wall oob.cpp -o oob && ./oob
g++ -std=c++20 -O2 -Wall -D_GLIBCXX_ASSERTIONS oob.cpp -o oob && ./oob

# 5. ten million ints, three ways (three runs)
g++ -std=c++20 -O2 -Wall timing.cpp -o timing && ./timing && ./timing && ./timing

# 6. vector<bool>
g++ -std=c++20 -O2 -Wall vbool.cpp -o vbool && ./vbool

rm -f layout grow invalid invalid_asan reserve oob timing vbool
