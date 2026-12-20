#!/bin/sh
# Reproduces every command shown in tools08. Run on a small VPS (Ubuntu 24.04,
# GCC 13.3, clang 18). Only the warning lines are kept (grep), so each tool's
# findings fit on one screen; drop the grep to see carets and analyzer paths.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r "gcc --version | head -1"
r "clang --version | head -1"

# 1. compiler warnings, one level at a time
r "gcc -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"
r "gcc -Wall -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"
r "gcc -Wall -Wextra -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"
r "gcc -O2 -Wall -Wextra -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"
r "gcc -O2 -Wall -Wextra -Wshadow -Wconversion -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"
r "clang -Wall -Wextra -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"

# how many warnings each switch turns on (GCC 13, C)
r "gcc -Q --help=warnings -Wall | grep -c '\[enabled\]'"
r "gcc -Q --help=warnings -Wall -Wextra | grep -c '\[enabled\]'"
r "gcc -Q --help=warnings | grep -E -- '-Wformat( |=|-security )'"

# -Weverything: everything, including the noise
r "clang -Weverything -c buggy.c -o /dev/null 2>&1 | grep -o '\[-W[a-z-]*\]' | sort | uniq -c"

# -Werror turns warnings into a failed build
r "gcc -Wall -Werror -c buggy.c -o /dev/null 2>&1 | grep -E 'error'"

# 2. static analyzers
r "gcc -fanalyzer -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"
r "clang --analyze -o /dev/null buggy.c 2>&1 | grep -E 'warning|error'"
r "clang --analyze -Xanalyzer -analyzer-max-loop -Xanalyzer 6 -o /dev/null buggy.c 2>&1 | grep -E 'warning|error'"

# 3. at run time: sanitizers see only what this run executes
r "gcc -g -ffile-prefix-map=\$PWD=. -fsanitize=address,undefined buggy.c -o buggy_asan 2>/dev/null"
r "./buggy_asan v 1 2>&1 | grep -E 'ERROR|WRITE|#0|SUMMARY'"

# 4. the fixed file passes every tool
r "gcc -O2 -Wall -Wextra -Wshadow -Wconversion -Werror -fanalyzer -c fixed.c -o /dev/null && echo gcc: clean"
r "clang -Wall -Wextra -Wshadow -Wconversion -Werror -c fixed.c -o /dev/null && echo clang: clean"
r "clang --analyze -o /dev/null fixed.c && echo clang --analyze: clean"
r "gcc -g -fsanitize=address,undefined fixed.c -o fixed_asan && ./fixed_asan v 1 && ./fixed_asan v 7"
rm -f buggy_asan fixed_asan
