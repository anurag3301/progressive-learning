#!/bin/sh
# Reproduces every command shown in rust08 (unsafe Rust and FFI).
# Run on a small VPS (Ubuntu 24.04, kernel 6.8, g++ 13.3, rustc 1.75, valgrind 3.22).
# raw.rs fails to compile on purpose.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }
r "rustc --version"
r "g++ --version | head -1"
r rustc --edition 2021 raw.rs
r rustc --edition 2021 powers.rs
r ./powers
r rustc --edition 2021 -g dangling.rs
r ./dangling
r "valgrind ./dangling 2>&1 | grep -E 'Invalid read|dangling::main|inside a block|free \\(|after free|ERROR SUMMARY'"
r rustc --edition 2021 layout.rs
r ./layout
r rustc --edition 2021 libc_call.rs
r ./libc_call
r rustc --edition 2021 cstr_temp.rs
r g++ -std=c++20 -O2 -Wall -c fdlib.cpp -o fdlib.o
r ar rcs libfdlib.a fdlib.o
r "nm libfdlib.a | grep ' T '"
r "printf 'hi from a file\n' > hello.txt"
r rustc --edition 2021 -O use_fdlib.rs -L . -l stdc++
r ./use_fdlib
r "strace -e trace=openat,read,close ./use_fdlib 2>&1 | sed -n '/hello.txt/,\$p'"
r rustc --edition 2021 -O --crate-type staticlib --print native-static-libs rslib.rs
r "nm librslib.a 2>/dev/null | grep ' T rs_'"
r g++ -std=c++20 -O2 main.cpp -L . -lrslib -o main
r ./main
r ls -l librslib.a libfdlib.a main
rm -f powers dangling layout libc_call cstr_temp fdlib.o libfdlib.a use_fdlib librslib.a main hello.txt
