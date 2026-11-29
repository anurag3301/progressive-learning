#!/bin/sh
# Second half of the demos (WSL Ubuntu 24.04, g++ 13.3)
set -x
g++ -### -c greet.cpp 2>&1 | grep -E '^ ' | cut -c1-110
g++ -### main.o greet.o -o hello 2>&1 | grep collect2 | tr ' ' '\n' | grep -E 'crt[^/]*\.o|^main.o|^greet.o|^-l|as-needed' | sed 's#.*/##'
g++ -c main.cpp
objdump -dr --no-show-raw-insn main.o | sed -n '/<main>:/,$p'
objdump -d main.o | grep call
g++ main.cpp greet.cpp greet2.cpp -o dup
rm -f *.o hello broken dup
