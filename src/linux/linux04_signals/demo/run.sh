#!/bin/sh
# Reproduces every command shown in linux04. Run on a small VPS (Ubuntu 24.04,
# kernel 6.8, gcc 13.3, strace 6.8, gdb 15.1). PIDs and counts differ per run.
uname -r
gcc --version | head -1
for p in defaults handler eintr unsafe unsafe2 mask naive graceful; do
    gcc -O2 -Wall -Wno-unused-result $p.c -o $p -pthread || exit 1
done

echo '--- 1. signal numbers'
bash -c "kill -l" | head -4

echo '--- 2. default actions'
./defaults
sleep 100 & pid=$!
kill -TERM $pid; wait $pid; echo "shell: exit status $?"

echo '--- 3. a handler, and what strace sees'
./handler
strace -e trace=rt_sigaction,kill,rt_sigreturn ./handler 2>&1 | grep -v '^my pid\|^back in'

echo '--- 4. EINTR and SA_RESTART'
./eintr

echo '--- 5a. malloc in a handler, single-threaded (glibc skips the lock)'
timeout 3 ./unsafe | tail -1; echo "exit status $? (of tail; unsafe was stopped by timeout)"
for i in 1 2 3; do
    timeout -s INT 3 gdb -q -batch -ex run -ex bt ./unsafe 2>&1 | grep -E '^#|SIGINT|SIGABRT|Fatal' | sed -E 's/ \(av=.*| \(assertion=.*//' | cut -c1-100
    echo "=== gdb run $i done"
done

echo '--- 5b. the same with one idle thread: deadlock'
timeout 10 ./unsafe2; echo "exit status $? (124 = killed by timeout)"
timeout -s INT 6 gdb -q -batch -ex run -ex bt ./unsafe2 2>&1 | grep -E '^#|SIGINT' | head -12

echo '--- 6. masks and pending signals'
./mask

echo '--- 7. shutdown: naive'
rm -f naive.log graceful.log
./naive & pid=$!
sleep 1; kill -TERM $pid; wait $pid; echo "exit status $?"
wc -c naive.log

echo '--- 8. shutdown: graceful'
./graceful & pid=$!
sleep 1; cat graceful.pid; kill -TERM $pid; wait $pid; echo "exit status $?"
wc -l graceful.log; tail -2 graceful.log; ls graceful.pid 2>&1

rm -f defaults handler eintr unsafe unsafe2 mask naive graceful naive.log graceful.log graceful.pid
