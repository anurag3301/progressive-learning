#!/bin/sh
# Reproduces every command shown in cpp23. Run on a small VPS (Ubuntu 24.04, g++ 13.3).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'g++ --version | head -1'

echo '--- 1. a value, or nothing'
r 'g++ -std=c++20 -O2 -Wall -Wextra maybe.cpp -o maybe'
r './maybe'

echo '--- 2. one of four states'
r 'g++ -std=c++20 -O2 -Wall -Wextra look.cpp -o look'
r './look'

echo '--- 3. the whole connection'
r 'g++ -std=c++20 -O2 -Wall -Wextra machine.cpp -o machine'
r './machine'

echo '--- 4. a new state, but nobody told describe()'
r 'g++ -std=c++20 -DDRAINING look.cpp -o look2 2>&1 | wc -l'
r 'g++ -std=c++20 -DDRAINING look.cpp -o look2 2>&1 | grep -o "const Draining&" | uniq -c'
r 'g++ -std=c++20 -DDRAINING look.cpp -o look2'

echo '--- 5. what the boxes weigh'
r 'g++ -std=c++20 -O2 -Wall -Wextra sizes.cpp -o sizes'
r './sizes'

rm -f maybe look look2 machine sizes
