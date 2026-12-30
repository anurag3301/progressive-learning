#!/bin/sh
# Reproduces every command shown in cpp22. Run on a small VPS (Ubuntu 24.04, g++ 13.3).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'g++ --version | head -1'
r 'echo volume=7 > settings.txt'
r 'echo secret > locked.txt; chmod 000 locked.txt'

echo '--- 1. the old wrapper'
r 'g++ -std=c++23 -O2 -Wall -Wextra old.cpp -o old'
r './old'

echo '--- 2. a number, and who it belongs to'
r 'g++ -std=c++23 -O2 -Wall -Wextra codes.cpp -o codes'
r './codes'

echo '--- 3. a file, or a reason'
r 'g++ -std=c++23 -O2 -Wall -Wextra open.cpp -o open'
r './open'

echo '--- 4. forgetting to look'
r 'g++ -std=c++23 -O2 -Wall -Wextra forget.cpp -o forget'
r './forget'

echo '--- 5. two steps'
r 'g++ -std=c++23 -O2 -Wall -Wextra chain.cpp -o chain'
r './chain'

echo '--- 6. what it costs'
r 'g++ -std=c++23 -O2 -Wall -Wextra cost.cpp -o cost'
r './cost'

rm -f old codes open forget chain cost settings.txt locked.txt
