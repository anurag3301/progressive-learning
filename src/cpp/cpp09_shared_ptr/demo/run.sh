#!/bin/sh
# Reproduces every command shown in cpp09. Run on Linux (Ubuntu 24.04,
# g++ 13.3, libstdc++ 13, gdb 15.1, valgrind 3.22).
set -x
g++ --version | head -1
CXX="g++ -std=c++20 -O2 -Wall -Wextra"

# 1. copies, moves, and the last owner
$CXX counts.cpp -o counts && ./counts

# 2. inside: two pointers, and a control block with two counts (gdb)
g++ -std=c++20 -O0 -g inspect.cpp -o inspect
gdb -q -batch -ex 'set debuginfod enabled off' -ex 'break 12' -ex run \
    -ex 'p a' -ex 'disable pretty-printer' -ex 'p a' -ex 'p *a._M_refcount._M_pi' \
    ./inspect 2>&1 | grep -E '^\$|_M_use_count|_M_weak_count'

# 3. allocations: new + shared_ptr vs make_shared, and a weak_ptr keeping the block
$CXX alloc.cpp -o alloc && ./alloc

# 4. a cycle leaks; weak_ptr fixes it
$CXX cycle.cpp -o cycle && ./cycle
valgrind --leak-check=full ./cycle 2>&1 | grep -E 'definitely lost|indirectly lost' | sed 's/^==[0-9]*== //'
$CXX -DWEAK cycle.cpp -o cycle_weak && ./cycle_weak
valgrind --leak-check=full ./cycle_weak 2>&1 | grep -E 'All heap blocks|definitely lost' | sed 's/^==[0-9]*== //'

# 5. shared_ptr(this): two control blocks
g++ -std=c++20 -O1 -g -fsanitize=address self.cpp -o self && ./self 2>&1 | grep -E '^s\.|~Session|ERROR|SUMMARY'
g++ -std=c++20 -O1 -g -fsanitize=address -DFIXED self.cpp -o self_fixed && ./self_fixed

# 6. the cost of a copy, single-threaded vs multi-threaded (small VPS, noisy)
$CXX refcost.cpp -o refcost && ./refcost && ./refcost
g++ -std=c++20 -O2 -S -masm=intel -fno-asynchronous-unwind-tables -fcf-protection=none copy.cpp -o - \
    | sed -n '/^_Z4copyRKSt10shared_ptrIiE:/,/\.size/p' | grep -vE '^\s*\.(p2align|size)'

rm -f counts inspect alloc cycle cycle_weak self self_fixed refcost
