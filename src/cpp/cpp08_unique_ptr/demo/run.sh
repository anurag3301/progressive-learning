#!/bin/sh
# Reproduces every command shown in cpp08. Run on Linux (Ubuntu 24.04, g++ 13.3, gdb 15.1).
set -x
g++ --version | head -1
CXX="g++ -std=c++20 -O2 -Wall -Wextra"

# 1. the problem: a raw owning pointer leaks on an exception
$CXX leak.cpp -o leak && ./leak
$CXX -DFIXED leak.cpp -o leak_fixed && ./leak_fixed

# 2. ownership transfer
$CXX transfer.cpp -o transfer && ./transfer
$CXX -DTRY_COPY transfer.cpp -o transfer_err 2>&1 | grep -E 'error|note' | head -4

# 3. the cost of the deleter
$CXX sizes.cpp -o sizes && ./sizes

# 4. the layout inside, in gdb (pretty printers off)
g++ -std=c++20 -O0 -g inspect.cpp -o inspect
gdb -q -batch -ex 'set debuginfod enabled off' -ex 'break 10' -ex run -ex 'disable pretty-printer' \
    -ex 'p up' -ex 'p ud' -ex 'p uf' ./inspect 2>&1 | grep '^\$'

# 5. deleters
$CXX deleters.cpp -o deleters && ./deleters

# 6. wrapping a C resource: FILE*
$CXX file.cpp -o file && ./file
strace -e trace=openat,close ./file 2>&1 >/dev/null | sed -n '/hostname/,$p'

# 7. hierarchies and arrays
$CXX hier.cpp -o hier && ./hier
$CXX -DVIRTUAL hier.cpp -o hier_virtual && ./hier_virtual

# 8. mistakes, caught by AddressSanitizer and by the compiler
for d in DOUBLE MISMATCH GETDELETE; do
    g++ -std=c++20 -O1 -g -fsanitize=address -D$d mistakes.cpp -o mistakes && ./mistakes 2>&1 | grep -E 'ERROR|SUMMARY'
done
g++ -std=c++20 -DEXPLICIT mistakes.cpp -o mistakes_err 2>&1 | grep -E 'error' | head -2
g++ -std=c++20 -DINCOMPLETE mistakes.cpp -o mistakes_err 2>&1 | grep -E 'error|required from here'

# 9. is it free? the caller's code for a raw pointer and for a unique_ptr argument
g++ -std=c++20 -O2 -fcf-protection=none -fno-stack-protector -fno-asynchronous-unwind-tables -S -o - abi.cpp \
    | sed -n '/^_Z8call_rawPi:/,/^\t\.size\t_Z8call_rawPi/p;/^_Z7call_upSt10unique_ptrIiSt14default_deleteIiEE:/,/^\tret/p' \
    | grep -E '^_Z|^\s+(jmp|pushq|subq|movq|movl|leaq|call|testq|je|addq|popq|ret)'

rm -f leak leak_fixed transfer transfer_err sizes inspect deleters file hier hier_virtual mistakes mistakes_err
