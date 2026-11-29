#!/bin/sh
# Reproduces every command shown in rust01. Run on Linux (Ubuntu 24.04,
# g++ 13.3, rustc 1.75). Some commands fail to compile on purpose.
set -x
g++ --version | head -1
rustc --version

# 1. the C++ handle: use after move compiles cleanly and fails at run time
g++ -std=c++20 -O2 -Wall -Wextra handle.cpp -o handle_cpp && ./handle_cpp
strace -e trace=openat,write,close -o trace_cpp.txt ./handle_cpp >/dev/null
sed -n '/rust01_a/,$p' trace_cpp.txt | grep -v 'write(1'

# 2. the Rust handle
rustc -O --edition 2021 handle.rs -o handle_rs && ./handle_rs
strace -e trace=openat,write,close -o trace_rs.txt ./handle_rs >/dev/null
sed -n '/rust01_a/,$p' trace_rs.txt
rustc -O --edition 2021 --cfg oops handle.rs -o handle_oops

# 3. Copy, Clone and move
rustc --edition 2021 copy.rs -o copy_rs && ./copy_rs
rustc --edition 2021 --cfg oops copy.rs -o copy_oops

# 4. the borrow rule
rustc --edition 2021 borrow.rs -o borrow_rs && ./borrow_rs
rustc --edition 2021 --cfg oops borrow.rs -o borrow_oops

# 5. dangling: Rust rejects it, C++ compiles it
rustc --edition 2021 dangle.rs -o dangle_rs
g++ -std=c++20 -O1 -g -Wall -Wextra dangle.cpp -o dangle_cpp && ./dangle_cpp | od -c | head -3
g++ -std=c++20 -O1 -g -fsanitize=address dangle.cpp -o dangle_asan && ./dangle_asan 2>&1 | head -12

# 6. drop order
rustc --edition 2021 droporder.rs -o droporder_rs && ./droporder_rs
g++ -std=c++20 -O2 -Wall droporder.cpp -o droporder_cpp && ./droporder_cpp
rustc --edition 2021 dropcall.rs -o dropcall_rs

rm -f handle_cpp handle_rs handle_oops copy_rs copy_oops borrow_rs borrow_oops dangle_rs \
      dangle_cpp dangle_asan droporder_rs droporder_cpp dropcall_rs trace_cpp.txt trace_rs.txt /tmp/rust01_a.txt /tmp/rust01_b.txt
