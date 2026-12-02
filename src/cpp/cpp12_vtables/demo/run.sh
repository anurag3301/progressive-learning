#!/bin/sh
# Reproduces every command shown in cpp12. Run on Linux (WSL Ubuntu 24.04, g++ 13.3, gdb 15.1, pahole).
set -x
g++ --version | head -1
CXX="g++ -std=c++20 -O2 -Wall -Wextra"

# 1. sizeof with and without virtual
$CXX sizes.cpp -o sizes && ./sizes

# 2. dynamic dispatch, and the vptr inside the object
$CXX shapes.cpp -o shapes && ./shapes

# 3. GCC's own view of the vtable: -fdump-lang-class writes <file>.001l.class
g++ -std=c++20 -O2 -fdump-lang-class -c shapes.cpp -o /dev/null
sed -n '/^Vtable for Shape/,/^$/p;/^Vtable for Circle/,/^$/p;/^Vtable for Square/,/^$/p' shapes.cpp.001l.class
sed -n '/^Class Circle/,/^$/p' shapes.cpp.001l.class

# 4. the same thing in gdb, pahole and nm (debug build)
g++ -std=c++20 -O0 -g shapes.cpp -o shapes_g
gdb -q -batch -ex 'set debuginfod enabled off' -ex 'break describe' -ex run \
    -ex 'p s' -ex 'info vtbl s' -ex 'p *(Circle*)&s' -ex 'x/6ag *(void***)&s - 2' \
    -ex continue -ex 'p s' -ex 'info vtbl s' ./shapes_g 2>&1 | grep -vE '^\[(Thread|Inferior)|^Breakpoint 1 at|libthread_db'
pahole -C Shape ./shapes_g
nm shapes_g | grep -E '_ZN6CircleD[01]Ev|_ZTV6Circle|_ZTI6Circle'

# 5. what a virtual call compiles to, and devirtualization at -O2
g++ -std=c++20 -O2 -fcf-protection=none -fno-asynchronous-unwind-tables -c dispatch.cpp -o dispatch.o
objdump -d -C --no-show-raw-insn -M att dispatch.o | grep -v '^$' | sed -n '/<call_/,$p'
objdump -dr -C --no-show-raw-insn dispatch.o | sed -n '/<call_circle/,/<call_disk/p'   # with relocations
g++ -std=c++20 -O2 -fdump-ipa-devirt -c dispatch.cpp -o /dev/null
grep -E 'Speculatively|devirtualiz' dispatch.cpp.*devirt* | head -10 || true
g++ -O2 -Q --help=optimizers | grep devirt
# the same file with clang 18 (what Compiler Explorer would show for clang)
clang++ --version | head -1
clang++ -std=c++20 -O2 -fcf-protection=none -c dispatch.cpp -o dispatch_clang.o
objdump -d -C --no-show-raw-insn -M att dispatch_clang.o | grep -v '^$' | sed -n '/<call_shape/,/<call_disk/p'

# 6. constructors and destructors
$CXX ctor.cpp -o ctor && ./ctor
$CXX -DPURE ctor.cpp -o ctor_pure && ./ctor_pure; echo "exit status $?"

# 7. multiple inheritance: two vptrs and a thunk
$CXX multi.cpp -o multi && ./multi
g++ -std=c++20 -O2 -fdump-lang-class -c multi.cpp -o /dev/null
sed -n '/^Vtable for Icon/,/^$/p' multi.cpp.001l.class
nm -C multi | grep -i thunk

# 8. the cost: depends on prediction (one run, numbers vary)
$CXX bench.cpp -o bench && ./bench && ./bench
$CXX -fdump-ipa-devirt -c bench.cpp -o /dev/null && grep -E 'polymorphic calls' bench.cpp.*devirt*

rm -f sizes shapes shapes_g dispatch.o dispatch_clang.o ctor ctor_pure multi bench *.class *.devirt* *.ipa*
