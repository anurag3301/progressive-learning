#!/bin/sh
# Reproduces every command shown in cpp03. WSL Ubuntu 24.04, g++ 13.3.
set -x
g++ --version | head -1
g++ -std=c++17 category.cpp -o category && ./category
g++ -std=c++17 overloads.cpp -o overloads && ./overloads
g++ -std=c++17 two.cpp -o two && ./two
g++ -std=c++17 bad_bind.cpp -o bad_bind
g++ -std=c++17 elision.cpp -o elision && ./elision
g++ -std=c++14 elision.cpp -o elision14
grep -n -B3 -A1 'move(_Tp&& __t)' /usr/include/c++/13/bits/move.h
g++ -std=c++17 -Wall -c pessimize.cpp -o pessimize.o
rm -f category overloads two bad_bind elision elision14 pessimize.o
