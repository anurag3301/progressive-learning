#!/bin/sh
# Reproduces every command shown in cpp02. Run on Linux (WSL Ubuntu 24.04, g++ 13.3).
# Each command is echoed with "$ " and its stdout+stderr follow in order.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'g++ --version | head -1'
r 'g++ -std=c++20 -O0 storage.cpp -o storage'
r './storage'
r 'nm -C storage | grep -E "Tracer|guard|tl$|global$|local$"'
r 'g++ -std=c++20 -O0 threads.cpp -o threads'
r './threads'
r 'g++ -std=c++20 -O0 exitorder.cpp -o exitorder'
r './exitorder'
r 'g++ -std=c++20 -Wall members.cpp -o members'
r './members'
r 'g++ -std=c++20 -O0 temps.cpp -o temps'
r './temps'
r 'g++ -std=c++20 -Wall -O0 dangle.cpp -o dangle'
r './dangle'
r 'g++ -std=c++20 -g -O0 leak.cpp -o leak'
r './leak'
r 'valgrind --leak-check=full ./leak'
r 'g++ -std=c++20 -O2 -c magic.cpp -o magic.o'
r 'objdump -d --no-show-raw-insn -C magic.o | head -22'
r 'objdump -dr --no-show-raw-insn -C magic.o | grep -E "R_X86_64_PLT32|>:"'
r 'g++ -std=c++20 -O2 -fno-threadsafe-statics -c magic.cpp -o magic2.o'
r 'objdump -dr --no-show-raw-insn -C magic2.o | grep -E "R_X86_64_PLT32|>:"'
rm -f storage threads exitorder members temps dangle leak magic.o magic2.o
