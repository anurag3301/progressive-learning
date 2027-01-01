#!/bin/sh
# Reproduces every command shown in cpp24. Run on a small VPS (Ubuntu 24.04, g++ 13.3).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'g++ --version | head -1'

echo '--- 1. a view looks at text that somebody else owns'
r 'g++ -std=c++20 -O2 -Wall -Wextra look.cpp -o look'
r './look'

echo '--- 2. looking should not need memory'
r 'g++ -std=c++20 -O2 -Wall -Wextra copies.cpp -o copies'
r './copies'

echo '--- 3. span: the same for a row of things'
r 'g++ -std=c++20 -O2 -Wall -Wextra span.cpp -o span'
r './span'

echo '--- 4. the owner is gone'
r 'g++ -std=c++20 -Wall -Wextra dangle.cpp -o dangle'
r 'g++ -std=c++20 -g -fsanitize=address dangle.cpp -o dangle_asan'
r './dangle_asan 2>&1 | grep -E "ERROR|^READ|freed by|in main" | sed "s# /.*/# #"'
r 'g++ -std=c++20 -g -fsanitize=address dangle_fixed.cpp -o dangle_fixed'
r './dangle_fixed'

echo '--- 5. the owner moved'
r 'g++ -std=c++20 -g -Wall -Wextra -fsanitize=address grow.cpp -o grow'
r './grow 2>&1 | grep -E "ERROR|^READ|freed by|in main" | sed "s# /.*/# #"'

echo '--- 6. does clang warn us?'
r 'clang++ --version | head -1'
r 'clang++ -std=c++20 -fsyntax-only dangle.cpp'
r 'clang++ -std=c++20 -Wall -Wextra -fsyntax-only grow.cpp'

rm -f look copies span dangle dangle_asan dangle_fixed grow
