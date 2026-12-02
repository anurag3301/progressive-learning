#!/bin/sh
# Reproduces every command shown in cpp10. Run on Linux (Ubuntu 24.04, g++ 13.3,
# strace 6.8). Also prints the man page and libstdc++ excerpts quoted in the video.
set -x
g++ --version | head -1
CXX="g++ -std=c++20 -O2 -Wall -Wextra"

# 1. the naive wrapper: implicit copy, double close, the wrong file closed
$CXX bad_copy.cpp -o bad_copy && ./bad_copy

# 2. UniqueFd: move, self-move, reset, release, vector, sizeof
$CXX basic.cpp -o basic && ./basic
strace -o basic.strace -e trace=openat,close ./basic > /dev/null
sed -n '/"a.txt"/,$p' basic.strace

# 2b. copying is a compile error
printf '#include "unique_fd.h"\nint main(){ UniqueFd a; UniqueFd b = a; }\n' > copy_err.cpp
$CXX -c copy_err.cpp -o /dev/null 2>&1 | grep -E 'error|deleted here' | sed 's/^.*copy_err/copy_err/'

# 3. an exception between open and close
$CXX leak.cpp -o leak && ./leak
sh -c 'ulimit -n 64; ./leak'

# 4. basic vs strong exception guarantee
$CXX strong.cpp -o strong && ./strong

# 5. pipe2 + fork + exec, O_CLOEXEC, and the write end that blocks EOF
$CXX pipe.cpp -o pipe && ./pipe
./pipe nocloexec
./pipe keep

# sources quoted in the video
zcat /usr/share/man/man2/close.2.gz | sed -n '/Dealing with error/,/^\.SH/p' | sed -n '55,90p'
zcat /usr/share/man/man2/pipe.2.gz | grep -n -B1 -A3 'O_CLOEXEC' | head -12
grep -n -A6 'operator=(__uniq_ptr_impl&& __u) noexcept' /usr/include/c++/13/bits/unique_ptr.h
grep -n -A7 'void reset(pointer __p) noexcept' /usr/include/c++/13/bits/unique_ptr.h | head -8

rm -f basic.strace bad_copy basic copy_err.cpp leak strong pipe a.txt b.txt log.txt app.log app2.log
