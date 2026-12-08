#!/bin/sh
# Reproduces every command shown in cpp17. Run on a small VPS (Ubuntu 24.04,
# g++ 13.3, clang 18, x86-64). td.cpp fails to compile on purpose.
g++ --version | head -1

echo '--- 1. the TD trick: the type appears in the error'
g++ -std=c++20 -c td.cpp -o /dev/null 2>&1 | grep -E 'error'
clang++ -std=c++20 -c td.cpp -o /dev/null 2>&1 | grep -E 'error'

echo '--- 2. template argument deduction, four parameter forms'
g++ -std=c++20 -O2 -Wall deduce.cpp -o deduce && ./deduce

echo '--- 3. auto, braces, decltype, decltype(auto)'
g++ -std=c++20 -O2 -Wall autos.cpp -o autos && ./autos

echo '--- 4. decltype(auto) and a dangling reference'
g++ -std=c++20 -O0 -Wall dangle.cpp -o dangle 2>&1 | grep -E 'warning|note'
./dangle
clang++ -std=c++20 -O0 dangle.cpp -o dangle_clang 2>&1 | grep -E 'warning'
./dangle_clang

echo '--- 5. typeid vs the compiler'
g++ -std=c++20 -O2 -Wall typeid.cpp -o typeid && ./typeid
echo PKi | c++filt -t

echo '--- 6. CTAD and a proxy'
g++ -std=c++20 -O2 -Wall ctad.cpp -o ctad && ./ctad

echo '--- 7. braces: auto vs a template'
g++ -std=c++20 -c braced.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -5

rm -f deduce autos dangle dangle_clang typeid ctad
