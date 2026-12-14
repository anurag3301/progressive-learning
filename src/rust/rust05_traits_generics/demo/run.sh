#!/bin/sh
# Reproduces every command shown in rust05. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, g++ 13.3, x86-64). Some compiles fail on purpose.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }

r rustc --version
r g++ --version \| head -1

echo '--- 1. one trait, two types, both dispatch styles'
r rustc -O --edition 2021 shapes.rs -o shapes
r ./shapes

echo '--- 2. implementing traits for other types'
r rustc -O --edition 2021 extend.rs -o extend
r ./extend
r rustc --edition 2021 orphan.rs

echo '--- 3. bounds are checked at the call and in the body'
r rustc --edition 2021 bound_err.rs
r rustc --edition 2021 body_err.rs

echo '--- 4. monomorphization: one copy per type'
r rustc -O --edition 2021 -C symbol-mangling-version=v0 mono.rs -o mono
r ./mono
r nm -C mono \| grep total

echo '--- 5. the assembly: static call vs vtable call'
r rustc -O --edition 2021 --crate-type=lib --emit asm -C llvm-args=-x86-asm-syntax=intel dispatch.rs -o dispatch.s
r "grep -vE '^\s*\.(cfi|p2align|type|size|globl|section|file|ident|text)|^\.Lfunc_end' dispatch.s"

echo '--- 6. object safety'
r "rustc --edition 2021 objsafe.rs 2>&1 | head -18"
r rustc -O --edition 2021 fixsafe.rs -o fixsafe
r ./fixsafe

echo '--- 7. what dynamic dispatch costs (timings vary; measured on a small VPS)'
r rustc -O --edition 2021 bench.rs -o bench
r ./bench

echo '--- 8. the same two styles in C++'
r g++ -std=c++20 -O2 -Wall compare.cpp -o compare
r ./compare

rm -f shapes extend mono dispatch.s fixsafe bench compare
