#!/bin/sh
# Reproduces every command shown in rust03. Run on a small VPS (Ubuntu 24.04,
# g++ 13.3, rustc 1.75). Some commands fail to compile on purpose.
set -x
g++ --version | head -1
rustc --version

# 1. the C-style tagged struct
g++ -std=c++20 -O2 -Wall tagged.cpp -o tagged && ./tagged
g++ -std=c++20 -O2 -Wall -DMISSING tagged.cpp -o tagged 2>&1 | grep -E 'warning|note' | head -3

# 2. the Rust state machine
rustc --edition 2021 state.rs -o state && ./state

# 3. exhaustiveness: forget one arm, then add a new state
rustc --edition 2021 --cfg missing state.rs -o state_bad
rustc --edition 2021 --cfg newstate state.rs -o state_bad

# 4. patterns
rustc --edition 2021 patterns.rs -o patterns && ./patterns
rustc --edition 2021 --cfg nounder patterns.rs -o patterns_bad 2>&1 | head -6

# 5. sizes and niches
rustc --edition 2021 -O sizes.rs -o sizes && ./sizes

# 6. the same machine in C++ with std::variant
g++ -std=c++20 -O2 -Wall state.cpp -o state_cpp && ./state_cpp
g++ -std=c++20 -O2 -DMISSING state.cpp -o state_cpp_bad 2>&1 | grep -m3 'error'
g++ -std=c++20 -O2 -DMISSING state.cpp -o state_cpp_bad 2>&1 | wc -l

rm -f tagged state state_bad patterns patterns_bad sizes state_cpp state_cpp_bad
