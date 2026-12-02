#!/bin/sh
# Reproduces every command shown in linux03. Run on Linux (WSL2 Ubuntu 24.04,
# gcc 13.3, strace 6.8). Each step's output goes to out/<name>.txt (WSL's
# console mixes interleaved stdout otherwise); most programs run with stdout
# piped through cat. PATH is reset because WSL appends Windows directories,
# and execvp then reports EACCES instead of ENOENT for a missing command.
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
mkdir -p out
{ uname -r; gcc --version | head -1; } > out/env.txt
for p in forkbasic buffer cow zombie orphan status minish; do
    gcc -O2 -Wall -Wno-unused-result $p.c -o $p || exit 1
done
./forkbasic | cat > out/forkbasic.txt
{ echo '$ ./buffer          # stdout is a terminal'; script -qc ./buffer /dev/null | tr -d '\r'; echo '$ ./buffer | cat    # stdout is a pipe'; ./buffer | cat; } > out/buffer.txt
./cow | cat > out/cow.txt
./zombie | cat > out/zombie.txt
{ echo '$ ./orphan | cat'; ./orphan | cat; echo '$ ./orphan sub | cat'; ./orphan sub | cat; } > out/orphan.txt
./status | cat > out/status.txt
printf 'echo hello world\nls -d /etc /nope\nnosuchcmd\nsleep 31\nexit\n' > input.txt
# the "sleep 31" child is killed from outside after 1 s
(sleep 1; pkill -f '^sleep 31$') &
./minish < input.txt > out/minish.txt 2>&1
wait
# the syscalls behind one command
printf 'true\nexit\n' | strace -f -e trace=clone,clone3,execve,wait4,exit_group ./minish > out/strace.txt 2>&1
rm -f forkbasic buffer cow zombie orphan status minish input.txt
