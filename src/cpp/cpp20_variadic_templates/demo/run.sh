#!/bin/sh
# Reproduces every command shown in cpp20. Run on a small VPS (Ubuntu 24.04,
# g++ 13.3, libstdc++ 13). Compiler errors are saved whole in out/*.txt.
mkdir -p out
g++ --version | head -1
CXX="g++ -std=c++20 -O2 -Wall -Wextra"

echo '--- 1. packs and what is deduced'
$CXX basics.cpp -o basics && ./basics

echo '--- 2. C++11 recursion, and the instantiations it leaves behind'
$CXX recursive.cpp -o recursive && ./recursive
g++ -std=c++20 -O0 recursive.cpp -o recursive0 && nm -C recursive0 | grep ' print' | sed 's/^[0-9a-f]* //'

echo '--- 3. fold expressions'
$CXX folds.cpp -o folds && ./folds
$CXX -c empty_bad.cpp > out/empty_bad.txt 2>&1; echo "exit status $?"
grep -E 'error' out/empty_bad.txt

$CXX -c noexpand_bad.cpp > out/noexpand_bad.txt 2>&1; echo "exit status $?"
grep -E 'error|note' out/noexpand_bad.txt | head -3

echo '--- 4. pack expansion patterns'
$CXX expand.cpp -o expand && ./expand
clang++ -std=c++20 -O2 expand.cpp -o expand_clang && ./expand_clang | tail -3

echo '--- 5. the type-safe log'
$CXX log.cpp -o log && ./log
g++ -std=c++20 -O0 log.cpp -o log0 && nm -C log0 > out/log0_nm.txt
# std::string's full name abbreviated; the lambda instances counted, not listed
STR='std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> >'
grep ' tl::log<' out/log0_nm.txt | grep -v lambda | sed "s/^[0-9a-f]* //; s/$STR/std::string/g; s/(tl::fmt<.*>, /(fmt<...>, /"
echo "lambda instances: $(grep -c 'tl::log<.*lambda' out/log0_nm.txt)"
$CXX -c log_bad1.cpp > out/log_bad1.txt 2>&1; echo "exit status $?"
grep -E 'error|throw' out/log_bad1.txt
$CXX -c log_bad2.cpp > out/log_bad2.txt 2>&1; echo "exit status $?"
grep -E 'error|note' out/log_bad2.txt | head -8

echo '--- 6. printf has no idea'
$CXX printf_bad.cpp -o printf_bad > out/printf_bad.txt 2>&1; echo "exit status $?"
grep -E 'warning' out/printf_bad.txt
./printf_bad; echo "exit status $?"

echo '--- 7. std::format does the same check'
$CXX -c format_bad.cpp > out/format_bad.txt 2>&1; echo "exit status $?"
grep -E 'error|expansion of .std::basic_format_string' out/format_bad.txt | head -4
grep -n -B2 -A6 'basic_format_string(const _Tp& __s)' /usr/include/c++/13/format
grep -n -A1 'using format_string =' /usr/include/c++/13/format

echo '--- 8. packs in the standard library'
grep -n -B2 -A1 'make_unique(_Args&&... __args)' /usr/include/c++/13/bits/unique_ptr.h | head -4
grep -n -A12 'emplace_back(_Args&&... __args)' /usr/include/c++/13/bits/vector.tcc | grep -n 'forward' | head -2

rm -f basics recursive recursive0 folds expand expand_clang log log0 printf_bad *.o core*
