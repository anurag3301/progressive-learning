#!/bin/sh
# Reproduces every command shown in cpp07. Run on Linux (small VPS: Ubuntu 24.04,
# g++ 13.3, libstdc++ 13). not_forwarding, hijack, braced and explicit -DPUSH are meant to fail to compile.
set -x
g++ --version | head -1
g++ -std=c++20 -O2 -Wall collapse.cpp -o collapse && ./collapse
g++ -std=c++20 -O2 -Wall forward.cpp -o forward && ./forward
g++ -std=c++20 -O2 -Wall make_logged.cpp -o make_logged && ./make_logged
g++ -std=c++20 -O2 -Wall emplace.cpp -o emplace && ./emplace
g++ -std=c++20 -O2 -Wall explicit.cpp -o explicit && ./explicit
g++ -std=c++20 -fsyntax-only -DPUSH explicit.cpp 2>&1 | grep error | head -2
g++ -std=c++20 -O2 -Wall twice.cpp -o twice && ./twice
g++ -std=c++20 -fsyntax-only not_forwarding.cpp 2>&1 | grep -E 'error|note' | head -4
g++ -std=c++20 -fsyntax-only hijack.cpp 2>&1 | grep -E 'error|required from' | head -4
g++ -std=c++20 -fsyntax-only -DFIXED hijack.cpp && echo 'hijack.cpp -DFIXED: compiles'
g++ -std=c++20 -fsyntax-only braced.cpp 2>&1 | grep -E 'error|deduce' | head -6
grep -n -B2 -A6 'forward(typename std::remove_reference<_Tp>::type& __t)' /usr/include/c++/13/bits/move.h
grep -n -B1 -A4 '^    make_unique(_Args&&... __args)' /usr/include/c++/13/bits/unique_ptr.h
grep -n -A16 '^      vector<_Tp, _Alloc>::$' /usr/include/c++/13/bits/vector.tcc | sed -n '1,20p'
rm -f collapse forward make_logged emplace explicit twice
