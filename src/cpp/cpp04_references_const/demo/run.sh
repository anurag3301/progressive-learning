#!/bin/sh
# Reproduces every command shown in the video. WSL Ubuntu 24.04, g++ 13.3.
exec 2>&1
set -x
g++ --version | head -1
g++ -O2 -S refptr.cpp -o - | grep -v '^\s*\.\(cfi\|file\|ident\|section\|size\|type\|p2align\|globl\|text\)'
g++ -std=c++20 -c bind.cpp -o /dev/null
g++ -std=c++20 -Wall extend.cpp -o extend && ./extend
g++ -std=c++20 -Wall -g -fsanitize=address extend2.cpp -o extend2 && ./extend2 2>&1 | head -6
g++ -std=c++20 -Wall -O0 dangle_local.cpp -o dangle_local; stdbuf -o0 ./dangle_local; echo "exit $?"
g++ -std=c++20 -Wall -O2 dangle_local.cpp -o dangle_local2; ./dangle_local2; echo "exit $?"
g++ -O2 -S dangle_local.cpp -o - 2>/dev/null | grep -A5 '^_Z3badv:' | grep -v cfi
g++ -std=c++20 -Wall -O2 vec_dangle.cpp -o vec_plain && ./vec_plain
g++ -std=c++20 -Wall -g -fsanitize=address vec_dangle.cpp -o vec_asan && ./vec_asan; echo "exit $?"
g++ -std=c++20 -c ptrconst.cpp -o /dev/null
g++ -std=c++20 -c constmem.cpp -o /dev/null
g++ -std=c++20 -Wall overload.cpp -o overload && ./overload
g++ -std=c++20 -Wall cache.cpp -o cache && ./cache
g++ -std=c++20 -Wall -O0 constcast.cpp -o cc0 && stdbuf -o0 ./cc0; echo "exit $?"
g++ -std=c++20 -Wall -O2 constcast.cpp -o cc2 && ./cc2; echo "exit $?"
rm -f extend2 extend dangle_local dangle_local2 vec_plain vec_asan overload cache cc0 cc2
