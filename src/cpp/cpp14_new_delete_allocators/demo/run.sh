#!/bin/sh
# Reproduces every command shown in cpp14. Run on a small VPS (Ubuntu 24.04,
# g++ 13.3, libstdc++ 13, x86-64).
set -x
g++ --version | head -1

# 1. a new expression, step by step
g++ -std=c++20 -O2 -Wall new_expr.cpp -o new_expr && ./new_expr

# 2. count every allocation
# (-Wno-mismatched-new-delete: GCC 13 flags the free() inside our replacement
#  operator delete after inlining it; malloc/free pairs are correct here)
g++ -std=c++20 -O2 -Wall -Wno-mismatched-new-delete count.cpp -o count && ./count

# 3. placement new
g++ -std=c++20 -O2 -Wall placement.cpp -o placement && ./placement

# 4. over-aligned types
g++ -std=c++20 -O2 -Wall -Wno-mismatched-new-delete align.cpp -o align && ./align
g++ -std=c++20 -O0 align.cpp -o align && ./align

# 5. an allocator
g++ -std=c++20 -O2 -Wall alloc.cpp -o alloc && ./alloc

# 6. mistakes: mismatched delete, allocation failure
g++ -std=c++20 -O2 -Wall mismatch.cpp -o mismatch && ./mismatch
g++ -std=c++20 -O1 -g -fsanitize=address mismatch.cpp -o mismatch && ./mismatch 2>&1 | head -12

rm -f new_expr count placement align alloc mismatch
