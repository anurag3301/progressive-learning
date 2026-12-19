#!/bin/sh
# Reproduces every command shown in arch07 (linking and loading). Run on a small VPS
# (Ubuntu 24.04, gcc 13.3, binutils 2.42, glibc 2.39, gdb 15.1). Addresses differ per run.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r "gcc --version | head -1 && ld --version | head -1 && ldd --version | head -1"

# 1. static vs dynamic
r "gcc -O2 hello.c -o hello_dyn && gcc -O2 -static hello.c -o hello_static && ls -l hello_dyn hello_static | awk '{print \$5, \$9}'"
r "file hello_dyn hello_static | sed 's/, BuildID[^,]*//'"
r "ldd hello_dyn hello_static"
r "strace ./hello_dyn 2>&1 | wc -l; strace ./hello_static 2>&1 | wc -l"
r "strace ./hello_dyn 2>&1 | grep -E 'execve|openat|mmap.*3, 0' | cut -c1-90"

# 2. our own shared library: soname, NEEDED, finding it at run time
r "gcc -O2 -fPIC -shared -Wl,-soname,libgreet.so.1 greet.c -o libgreet.so.1 && ln -sf libgreet.so.1 libgreet.so && ls libgreet*"
r "gcc -O2 app.c -L. -lgreet -o app && ./app"
r "LD_LIBRARY_PATH=. ./app"
r "gcc -O2 app.c -L. -lgreet -Wl,-rpath,'\$ORIGIN' -o app && readelf -d app | grep -E 'NEEDED|RUNPATH|FLAGS' && ./app"
r "LD_DEBUG=libs ./app 2>&1 | grep -E 'find library|trying file|calling init' | sed -e 's/^ *[0-9]*: *//' -e \"s|\$PWD|.|g\""

# 3. PLT and GOT: lazy binding, made visible with -z lazy (Ubuntu links with -z now by default)
r "gcc -O1 lazy.c -o now && readelf -d now | grep FLAGS"
r "gcc -O1 -Wl,-z,lazy lazy.c -o lazy && readelf -d lazy | grep FLAGS"
r "objdump -d --no-show-raw-insn -j .plt.sec lazy | grep -A3 '<puts@plt>:'"
r "objdump -R lazy | grep -E 'OFFSET|JUMP_SLOT'"
r "gdb -q -batch -ex 'break main' -ex run -ex \"x/a &'puts@got.plt'\" -ex 'break after' -ex continue -ex \"x/a &'puts@got.plt'\" ./lazy 2>&1 | grep got.plt"
r "gdb -q -batch -ex 'break main' -ex run -ex \"x/a &'puts@got.plt'\" ./now 2>&1 | grep got.plt"

# 4. LD_PRELOAD: interpose malloc and free
r "gcc -O2 -Wall -fPIC -shared mallocspy.c -o mallocspy.so"
r "LD_PRELOAD=./mallocspy.so ./app"
r "SPY_VERBOSE=1 LD_PRELOAD=./mallocspy.so ./app"
r "LD_PRELOAD=./mallocspy.so ls / > /dev/null"
r "LD_PRELOAD=./mallocspy.so ./hello_static"
r "LD_DEBUG=bindings LD_PRELOAD=./mallocspy.so ./app 2>&1 | grep -E \"symbol \\\`(malloc|greet)'\" | sed -e 's/^ *[0-9]*: *//' -e \"s|\$PWD|.|g\""
rm -f hello_dyn hello_static libgreet.so libgreet.so.1 app now lazy mallocspy.so
