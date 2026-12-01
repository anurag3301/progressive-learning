#!/bin/sh
# Reproduces every command shown in rust02. Run on Linux (Ubuntu 24.04,
# g++ 13.3, rustc 1.75). Several commands fail to compile on purpose.
set -x
g++ --version | head -1
rustc --version

# 1. C++ iterator invalidation: compiles, ASan finds the use after free
g++ -std=c++20 -O1 -g -Wall -Wextra invalidate.cpp -o inval_cpp && ./inval_cpp
g++ -std=c++20 -O1 -g -fsanitize=address invalidate.cpp -o inval_asan && ./inval_asan 2>&1 | head -24

# 2. the same loop in Rust: E0502
rustc --edition 2021 invalidate.rs -o inval_rs

# 3. loops that compile
rustc --edition 2021 fixes.rs -o fixes && ./fixes

# 4. aliasing: what noalias buys
rustc -O --edition 2021 --crate-type=lib --emit asm -C llvm-args=-x86-asm-syntax=intel alias.rs -o alias_rs.s
grep -A4 '^store_two:' alias_rs.s
g++ -O2 -S -masm=intel -fno-asynchronous-unwind-tables alias.cpp -o alias_cpp.s
grep -A6 '^_Z9store_twoRiS_:' alias_cpp.s
grep -A6 '^_Z18store_two_restrictRiS_:' alias_cpp.s

# 5. the borrow rules one at a time
rustc --edition 2021 borrows.rs -o borrows && ./borrows
rustc --edition 2021 --cfg mutmut borrows.rs -o borrows_bad
rustc --edition 2021 --cfg scope borrows.rs -o borrows_bad

# 6. lifetime parameters
rustc --edition 2021 longest.rs -o longest && ./longest
rustc --edition 2021 --cfg nolife longest.rs -o longest_bad
rustc --edition 2021 --cfg short longest.rs -o longest_bad

# 7. a struct holding a reference
rustc --edition 2021 parser.rs -o parser && ./parser
rustc --edition 2021 --cfg early parser.rs -o parser_bad

# 8. disjoint borrows
rustc --edition 2021 split.rs -o split && ./split
rustc --edition 2021 --cfg oops split.rs -o split_bad

# 9. RefCell: the same rule at run time
rustc --edition 2021 refcell.rs -o refcell && ./refcell

rm -f inval_cpp inval_asan inval_rs fixes alias_rs.s alias_cpp.s borrows borrows_bad \
      longest longest_bad parser parser_bad split split_bad refcell
