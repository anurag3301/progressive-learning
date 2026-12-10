#!/bin/sh
# Reproduces every command shown in linux05. Run on a small VPS (Ubuntu 24.04,
# kernel 6.8, gcc 13.3, strace 6.8). PIDs, fd numbers and timings differ per run.
uname -r
gcc --version | head -1
for p in basic eof lswc capacity atomic sigpipe buffering fifo; do
    gcc -O2 -Wall -Wno-unused-result $p.c -o $p || exit 1
done

echo '--- 1. one pipe, one process'
./basic

echo '--- 2. EOF needs every write end closed'
./eof
timeout 3 ./eof leak; echo "exit status $? (124 = killed by timeout)"

echo '--- 3. ls /etc | wc -l, by the shell and by hand'
ls /etc | wc -l
./lswc
# one trace file per process (-ff), so the three processes do not interleave;
# ENOENT lines are execlp() searching PATH, dropped
strace -ff -o tr -e trace=pipe2,dup2,execve,wait4 -e signal=none ./lswc > /dev/null
for f in tr.*; do
    echo "== pid ${f#tr.}"
    grep -v 'ENOENT\|exited with' $f | sed 's/, 0x7ff[0-9a-f]* \/\* [0-9]* vars \*\//, envp/'
done
rm -f tr.*

echo '--- 4. capacity'
./capacity
cat /proc/sys/fs/pipe-max-size
grep -n 'define PIPE_BUF' /usr/include/linux/limits.h
H=/usr/src/linux-headers-$(uname -r)/include/linux/pipe_fs_i.h
grep -n 'PIPE_DEF_BUFFERS' $H | head -3
grep -n -A8 '^struct pipe_buffer {' $H
grep -n -A12 '^struct pipe_inode_info {' $H

echo '--- 5. atomic writes'
for n in 512 4096 4097 65536 100000; do ./atomic $n; done
for i in 1 2 3; do ./atomic 4097; done

echo '--- 6. SIGPIPE'
./sigpipe; echo "exit status $?"
./sigpipe ignore; echo "exit status $?"
bash -c 'yes | head -2; echo "PIPESTATUS: ${PIPESTATUS[*]}"'
bash -c 'kill -l 13'

echo '--- 7. stdio buffering'
script -qc ./buffering /dev/null | tr -d '\r'
./buffering | cat
./buffering 2>&1 | cat

echo '--- 8. FIFOs'
mkfifo myfifo; ls -l myfifo | cut -c1-10; stat -c '%F' myfifo; rm myfifo
./fifo

echo '--- 9. throughput (small VPS)'
for i in 1 2 3; do dd if=/dev/zero bs=64k count=32768 2>/dev/null | dd of=/dev/null bs=64k 2>&1 | tail -1; done

rm -f basic eof lswc capacity atomic sigpipe buffering fifo myfifo
