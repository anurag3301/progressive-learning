#!/bin/sh
# build_naive.sh: looks harmless, but no two runs give the same files.
set -e
python3 gen_features.py > features.h
for f in $(find "$PWD" -name '*.c'); do
    gcc -g -O2 -c "$f"
done
gcc -g -o shrink $(find . -name '*.o')
tar -czf shrink.tar.gz shrink
