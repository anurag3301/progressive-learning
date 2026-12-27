#!/bin/sh
# steps.sh: apply the fixes one at a time. After each one, build twice (two directories,
# two times, two file orders) and count what still differs in the program.
W=/dev/shm/rb
build() {   # build <dir> <level>
    cd "$1"; L=$2
    if [ $L -ge 1 ]; then export SOURCE_DATE_EPOCH=1798416000; else unset SOURCE_DATE_EPOCH; fi
    if [ $L -ge 2 ]; then MAP="-ffile-prefix-map=$PWD=."; else MAP=; fi
    if [ $L -ge 3 ]; then ORDER=sort; else ORDER=cat; fi
    if [ $L -ge 4 ]; then GEN=--sorted; else GEN=; fi
    rm -f *.o shrink; python3 gen_features.py $GEN > features.h
    for f in $(find "$PWD" -name '*.c' | $ORDER); do gcc -g -O2 $MAP -c "$f"; done
    gcc -g -o shrink $(find . -name '*.o' | $ORDER)
}
L=0
for name in "nothing fixed" "+ SOURCE_DATE_EPOCH" "+ -ffile-prefix-map" "+ sorted file list" "+ sorted generator"; do
    (build $W/alice/shrink $L); sleep 1.1; (build $W/bob/work/shrink $L)
    n=$(cmp -l $W/alice/shrink/shrink $W/bob/work/shrink/shrink 2>/dev/null | wc -l)
    if [ $n = 0 ]; then v=identical; else v=different; fi
    printf '%-24s %6d bytes differ   %s\n' "$name" $n $v
    L=$((L + 1))
done
