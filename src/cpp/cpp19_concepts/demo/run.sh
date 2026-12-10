#!/bin/sh
# Reproduces every command shown in cpp19. Run on Linux (Ubuntu 24.04,
# gcc 13.3, clang 18). Error output is saved under out/ (kept in git).
set -x
g++ --version | head -1
clang++ --version | head -1
mkdir -p out

# 1. the constrained checksum on good types, and the concepts as booleans
g++ -std=c++20 -O2 -Wall -Wextra good.cpp -o good && ./good

# 2. overloading on constraints, requires expressions, if constexpr
g++ -std=c++20 -O2 -Wall -Wextra overload.cpp -o overload && ./overload

# 3. one mistake (a list of strings), three versions, two compilers
for w in 1 2 3; do
    g++ -std=c++20 -c -DWHICH=$w bad.cpp -o /dev/null > out/gcc_$w.txt 2>&1
    clang++ -std=c++20 -c -DWHICH=$w bad.cpp -o /dev/null > out/clang_$w.txt 2>&1
done
wc -l out/gcc_?.txt out/clang_?.txt
grep -c 'error' out/gcc_1.txt out/gcc_2.txt out/gcc_3.txt
grep -n 'error\|note: the\|note:   the\|evaluated to\|not satisf\|required for\|candidate' out/gcc_3.txt | head -20
grep -n 'error' out/gcc_1.txt | head -5
grep -n 'error\|note' out/gcc_2.txt | head -12
grep -n 'error\|note' out/clang_3.txt | head -12

# 3b. the classic: sorting a std::list, unconstrained vs constrained
for w in 1 2; do
    g++ -std=c++20 -c -DWHICH=$w sort_bad.cpp -o /dev/null > out/sort_$w.txt 2>&1
done
wc -l out/sort_1.txt out/sort_2.txt
grep -c 'error' out/sort_1.txt out/sort_2.txt
grep -n 'error' out/sort_1.txt | head -3
grep -n 'error\|note: the\|satisf\|evaluated' out/sort_2.txt | head -12

# 4. the subsumption trap
g++ -std=c++20 -c ambig.cpp -o /dev/null > out/ambig.txt 2>&1
grep -n 'error\|note: cand' out/ambig.txt | head -6

# 5. the library: how libstdc++ spells std::integral and std::same_as
grep -n -A3 'concept integral\|concept same_as\|concept __same_as' /usr/include/c++/13/concepts | head -20

rm -f good overload
