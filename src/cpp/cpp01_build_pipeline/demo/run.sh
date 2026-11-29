#!/bin/sh
# Reproduces every command shown in the video. Run on Linux (WSL Ubuntu 24.04, g++ 13.3).
set -x
g++ --version | head -1
g++ -E main.cpp
echo '#include <iostream>' | g++ -E -x c++ - | wc -l
g++ -S -O2 greet.cpp -o - | grep -v '^\s*\.\(cfi\|file\|ident\|section\|size\|type\|p2align\|globl\)' | head -30
g++ -c main.cpp greet.cpp
file greet.o
nm greet.o
nm main.o
nm -C main.o
echo _Z5greetPKc | c++filt
g++ main.o greet.o -o hello
./hello
nm -C hello | grep -E ' (T|U) ' | head -20
g++ main.cpp -o broken
ldd hello
g++ -### main.o greet.o -o hello 2>&1 | grep -E 'collect2|ld' | tr ' ' '\n' | grep -E 'crt|\.o$|-l' | head -20
