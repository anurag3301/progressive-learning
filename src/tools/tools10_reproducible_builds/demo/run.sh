#!/bin/bash
# Reproduces every command shown in tools10. Run with bash on a small VPS (Ubuntu 24.04, gcc 13.3).
# The work happens in /dev/shm/rb: on tmpfs, find lists files in an order that depends on how
# they were created. Two copies of app/ stand for two developers, alice and bob.
r() { printf '%s\n' "\$ $*"; bash -c "$*" 2>&1; echo; }
D=$PWD; W=/dev/shm/rb; rm -rf $W; mkdir -p $W/alice/shrink $W/bob/work/shrink
cp app/* $W/alice/shrink/
for f in $(ls -r app); do cp app/$f $W/bob/work/shrink/; done      # same files, other order
cd $W

r "gcc --version | head -1; ld --version | head -1; tar --version | head -1; python3 --version"
echo '--- 1. two builds of the same source'
r "diff -r alice/shrink bob/work/shrink && echo same source"
r "(cd alice/shrink && sh build_naive.sh)"
sleep 2
r "(cd bob/work/shrink && sh build_naive.sh)"
r "sha256sum alice/shrink/shrink bob/work/shrink/shrink"
r "alice/shrink/shrink"
r "bob/work/shrink/shrink"

echo '--- 2. find the differences'
r "cmp -l alice/shrink/shrink bob/work/shrink/shrink | wc -l"
r "strings alice/shrink/shrink > a.txt; strings bob/work/shrink/shrink > b.txt; diff a.txt b.txt | grep -E '/dev/shm|:[0-9][0-9]:'"
r "for d in alice bob/work; do readelf --debug-dump=info \$d/shrink/shrink | grep -m1 DW_AT_comp_dir; done"
r "for d in alice bob/work; do readelf -n \$d/shrink/shrink | grep 'Build ID'; done"
r "for d in alice bob/work; do strip -o \$d/stripped \$d/shrink/shrink; done; sha256sum alice/stripped bob/work/stripped"

echo '--- 3. time'
cp $D/stamp.c .
r "gcc stamp.c -o s1; sleep 1; gcc stamp.c -o s2; ./s1; ./s2; cmp s1 s2"
r "export SOURCE_DATE_EPOCH=1798416000; gcc stamp.c -o s1; sleep 1; gcc stamp.c -o s2; ./s1; cmp s1 s2 && echo identical"
r "date -u -d @1798416000"
r "SOURCE_DATE_EPOCH=yesterday gcc stamp.c -o s1"
r "gcc -Wdate-time -c stamp.c -o /dev/null"

echo '--- 4. paths'
cd alice/shrink
r "gcc -g -c \$PWD/registry.c -o r.o; strings r.o | grep /dev/shm; readelf --debug-dump=info r.o | grep -m1 comp_dir"
r "gcc -g -ffile-prefix-map=\$PWD=. -c \$PWD/registry.c -o r.o; strings r.o | grep -c /dev/shm; readelf --debug-dump=info r.o | grep -m1 comp_dir"
r "readelf --debug-dump=info r.o | grep -m1 producer"
rm -f r.o
cd $W

echo '--- 5. order'
r "cd alice/shrink; find . -name 'codec_*.c'"
r "cd bob/work/shrink; find . -name 'codec_*.c'"
r "for i in 1 2 3; do python3 alice/shrink/gen_features.py | grep '    ' | tr -d '\\n'; echo; done"
r "locale -a | tr '\\n' ' '"
r "printf 'b\\nA\\na\\nB\\n' > names; LC_ALL=C sort names | tr '\\n' ' '; LC_ALL=en_US.UTF-8 sort names | tr '\\n' ' '"

echo '--- 6. packages'
FLAGS='--sort=name --mtime=@1798416000 --owner=0 --group=0 --numeric-owner --mode=u=rwX,go=rX'
r "cp s2 prog; tar -cf 1.tar prog; sleep 1; touch prog; tar -cf 2.tar prog; cmp 1.tar 2.tar"
echo "\$ FLAGS='$FLAGS'"; export FLAGS
r "tar \$FLAGS -cf 1.tar prog; touch prog; chmod 700 prog; tar \$FLAGS -cf 2.tar prog; cmp 1.tar 2.tar && echo identical; TZ=UTC tar -tvf 2.tar"
r "gzip -c 1.tar > 1.gz; sleep 1; touch 1.tar; gzip -c 1.tar > 2.gz; cmp 1.gz 2.gz"
r "gzip -nc 1.tar > 1.gz; sleep 1; touch 1.tar; gzip -nc 1.tar > 2.gz; cmp 1.gz 2.gz && echo identical"
r "gcc -c stamp.c -o s.o; ar rcU 1.a s.o; sleep 1; touch s.o; ar rcU 2.a s.o; cmp 1.a 2.a"
r "rm -f *.a; ar rc 1.a s.o; sleep 1; touch s.o; ar rc 2.a s.o; cmp 1.a 2.a && echo identical; TZ=UTC ar tv 2.a"

echo '--- 7. random names inside the compiler'
cd alice/shrink
r "gcc -flto -c registry.c -o 1.o; gcc -flto -c registry.c -o 2.o; cmp 1.o 2.o; for i in 1 2; do readelf -SW \$i.o | grep -m1 -o 'gnu.lto_.inline[^ ]*'; done"
r "for i in 1 2; do gcc -flto -frandom-seed=registry.c -c registry.c -o \$i.o; done; cmp 1.o 2.o && echo identical"
rm -f 1.o 2.o
cd $W

echo '--- 8. one fix at a time'
echo '$ sh steps.sh'; sh $D/steps.sh; echo

echo '--- 9. the reproducible build, under hostile conditions'
rm -f alice/shrink/*.o bob/work/shrink/*.o
r "(cd alice/shrink && sh build_repro.sh)"
sleep 1
r "(cd bob/work/shrink && umask 077 && TZ=Asia/Kolkata LC_ALL=en_US.UTF-8 HOME=/ sh build_repro.sh)"
r "sha256sum alice/shrink/shrink bob/work/shrink/shrink"
r "sha256sum alice/shrink/shrink.tar.gz bob/work/shrink/shrink.tar.gz"
r "bob/work/shrink/shrink"

echo '--- 10. the toolchain is an input too'
r "readelf -p .comment alice/shrink/shrink"
cd alice/shrink
r "gcc -O2 -c registry.c -o a.o; gcc -O1 -c registry.c -o b.o; cmp a.o b.o; clang -O2 -c registry.c -o c.o; cmp a.o c.o"
cd $D; rm -rf $W
