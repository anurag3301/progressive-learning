#!/bin/sh
# Reproduces every command shown in cpp06. Run on Linux (WSL Ubuntu 24.04, g++ 13.3).
set -x
g++ --version | head -1
g++ -std=c++20 -O2 -Wall mystr.cpp -o mystr && ./mystr
g++ -std=c++20 -O2 -Wall moved_from.cpp -o moved_from && ./moved_from
g++ -std=c++20 -O2 -Wall nomove.cpp -o nomove && ./nomove
g++ -std=c++20 -O2 -Wall growth.cpp -o growth && ./growth
./growth big
g++ -std=c++20 -O2 -Wall dtor.cpp -o dtor && ./dtor
g++ -std=c++20 -O2 -Wall elision.cpp -o elision && ./elision
g++ -std=c++14 -O2 -fno-elide-constructors elision.cpp -o elision14 && ./elision14
g++ -std=c++20 -O2 -Wall nothrow.cpp -o nothrow && echo "nothrow.cpp: static_assert passed"
g++ -std=c++20 -O2 cost.cpp -o cost && ./cost && ./cost && ./cost
grep -n 'move_if_noexcept' /usr/include/c++/13/bits/stl_uninitialized.h /usr/include/c++/13/bits/stl_iterator.h | head
rm -f nothrow mystr moved_from nomove growth dtor elision elision14 cost
