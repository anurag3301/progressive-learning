## What you need

A Linux shell with `gcc` and `strace`. These outputs are from **gcc 13.3** and **strace 6.8** on Ubuntu 24.04 under WSL 2:

```output
6.18.33.2-microsoft-standard-WSL2
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Put the `.c` files from the next slides in one folder and build each one the same way:

```sh
gcc -O2 -Wall -Wno-unused-result forkbasic.c -o forkbasic
```

Most programs are run with `| cat` so stdout is a pipe, as in the video. PIDs and addresses differ on every run.

---

## fork: one call, two returns

```c forkbasic.c
// fork basics: one call, two returns. And the child's memory is a copy (x).
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

int x = 10;

int main(void) {
    printf("before fork: pid=%d\n", getpid());
    fflush(stdout);                      // empty the stdio buffer before fork

    pid_t pid = fork();
    if (pid < 0) { perror("fork"); return 1; }
    if (pid == 0) {                      // child
        x += 1;
        printf("child : fork returned %d, pid=%d ppid=%d, x=%d at %p\n",
               pid, getpid(), getppid(), x, (void*)&x);
        exit(0);
    }
    waitpid(pid, NULL, 0);               // parent
    printf("parent: fork returned %d, pid=%d, x=%d at %p\n",
           pid, getpid(), x, (void*)&x);
    return 0;
}
```

```sh
./forkbasic | cat
```

```output
before fork: pid=1408
child : fork returned 0, pid=1410 ppid=1408, x=11 at 0x5dfc57b4a010
parent: fork returned 1410, pid=1408, x=10 at 0x5dfc57b4a010
```

- the child sees **0**, the parent sees the **child's PID**
- same virtual address for `x`, different values: each process has its own copy

---

## Copy-on-write, measured

```c cow.c
// Copy-on-write, measured: fork a process with 256 MiB of touched memory,
// then count page faults in the child while it writes to every page.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static long minflt(void) {
    struct rusage r;
    getrusage(RUSAGE_SELF, &r);
    return r.ru_minflt;
}

int main(void) {
    size_t size = 256u << 20, page = (size_t)sysconf(_SC_PAGESIZE);
    char* buf = malloc(size);
    memset(buf, 1, size);                                    // really touch every page
    printf("parent: %zu MiB touched = %zu pages of %zu bytes\n", size >> 20, size / page, page);

    fflush(stdout);                                          // before fork, always
    double t0 = now_ms();
    pid_t pid = fork();
    if (pid == 0) {
        double t1 = now_ms();
        long f0 = minflt();
        for (size_t i = 0; i < size; i += page) buf[i] = 2;  // write 1 byte per page
        long f1 = minflt();
        double t2 = now_ms();
        printf("child : fork took %.2f ms\n", t1 - t0);
        printf("child : 1st write pass -> %ld page faults, %.1f ms\n", f1 - f0, t2 - t1);
        f0 = minflt();
        t1 = now_ms();
        for (size_t i = 0; i < size; i += page) buf[i] = 3;  // pages are private now
        printf("child : 2nd write pass -> %ld page faults, %.1f ms\n", minflt() - f0, now_ms() - t1);
        fflush(stdout);                                      // _exit does not flush stdio
        _exit(0);
    }
    waitpid(pid, NULL, 0);
    printf("parent: buf[0] is still %d\n", buf[0]);
    return 0;
}
```

---

## Run it

```sh
./cow | cat
```

```output
parent: 256 MiB touched = 65536 pages of 4096 bytes
child : fork took 5.24 ms
child : 1st write pass -> 65536 page faults, 226.9 ms
child : 2nd write pass -> 0 page faults, 1.1 ms
parent: buf[0] is still 1
```

- `fork` of a 256 MiB process takes a few ms: only page tables are copied, pages are shared read-only
- the child's first write to each page faults once and copies that page: **65536 faults**
- the second pass has **0 faults**: the pages are private now
- the parent's memory is untouched

---

## printf, then fork: the classic surprise

```c buffer.c
// The classic surprise: printf without fflush, then fork.
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    printf("hello from %d\n", getpid());   // stays in the stdio buffer if stdout is a pipe
    if (fork() == 0) return 0;              // child returns from main: exit flushes its copy
    wait(NULL);
    return 0;                               // the parent flushes its copy too
}
```

```sh
./buffer
./buffer | cat
```

```output
$ ./buffer          # stdout is a terminal
hello from 1413
$ ./buffer | cat    # stdout is a pipe
hello from 1415
hello from 1415
```

(The demo script runs the first one under `script` to give it a terminal; in your shell just type it.)

- on a terminal, stdout is line-buffered: the line is written **before** `fork`
- into a pipe it is still in the buffer, `fork` copies the buffer, and **both** processes flush it
- fix: `fflush(stdout)` before every `fork`

---

## Decoding the wait status

```c status.c
// Decoding the wait status: a normal exit, or killed by a signal.
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static void report(const char* what, pid_t pid) {
    int st;
    waitpid(pid, &st, 0);
    if (WIFEXITED(st))
        printf("%-10s status 0x%04x: exited, code %d\n", what, st, WEXITSTATUS(st));
    else if (WIFSIGNALED(st))
        printf("%-10s status 0x%04x: signal %d (%s)\n", what, st, WTERMSIG(st),
               strsignal(WTERMSIG(st)));
    fflush(stdout);                             // or the next fork copies the buffer
}

int main(void) {
    pid_t a = fork();
    if (a == 0) exit(3);
    report("exit(3)", a);

    pid_t b = fork();
    if (b == 0) exit(258);                      // only the low 8 bits survive
    report("exit(258)", b);

    pid_t c = fork();
    if (c == 0) { volatile int* p = NULL; return *p; }   // segfault
    report("NULL read", c);

    pid_t d = fork();
    if (d == 0) pause();
    kill(d, SIGKILL);
    report("SIGKILL", d);
    return 0;
}
```

```sh
./status | cat
```

```output
exit(3)    status 0x0300: exited, code 3
exit(258)  status 0x0200: exited, code 2
NULL read  status 0x008b: signal 11 (Segmentation fault)
SIGKILL    status 0x0009: signal 9 (Killed)
```

- a normal exit puts the code in the **second byte**; only 8 bits survive, so 258 becomes 2
- a signal death puts the signal number in the **low 7 bits**; `0x80` means a core dump was requested
- always use `WIFEXITED`/`WEXITSTATUS`/`WIFSIGNALED`/`WTERMSIG`, never the raw number

---

## A zombie

```c zombie.c
// A zombie: the child has exited, the parent has not called wait yet.
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

static void ps(pid_t parent) {
    char cmd[128];
    snprintf(cmd, sizeof cmd, "ps -o pid,ppid,stat,comm --pid %d --ppid %d", parent, parent);
    fflush(stdout);
    system(cmd);
}

int main(void) {
    pid_t pid = fork();
    if (pid == 0) _exit(7);                 // the child exits at once
    sleep(1);                               // the parent is busy, no wait yet
    printf("child %d has exited, the parent has not waited:\n", pid);
    ps(getpid());
    int st;
    waitpid(pid, &st, 0);
    printf("waitpid -> exit code %d. After the wait:\n", WEXITSTATUS(st));
    ps(getpid());
    return 0;
}
```

```sh
./zombie | cat
```

```output
child 1423 has exited, the parent has not waited:
    PID    PPID STAT COMMAND
   1421    1368 S+   zombie
   1423    1421 Z+   zombie
   1426    1421 S+   sh
waitpid -> exit code 7. After the wait:
    PID    PPID STAT COMMAND
   1421    1368 S+   zombie
   1428    1421 S+   sh
```

- the exited child stays in the table with state **`Z`** until its parent waits, holding its exit code
- after `waitpid` returns 7, the entry is gone (`sh` is the shell `system()` started for `ps`)

---

## Orphans and subreapers

```c orphan.c
// Orphans: the parent exits first. Who becomes the new parent?
// Plain run, then "sub": the grandparent marks itself a child subreaper.
#include <stdio.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <unistd.h>

static void comm_of(pid_t p, char* out, size_t n) {
    char path[64];
    snprintf(path, sizeof path, "/proc/%d/comm", p);
    FILE* f = fopen(path, "r");
    snprintf(out, n, "?");
    if (f) { fscanf(f, "%63s", out); fclose(f); }
}

int main(int argc, char** argv) {
    if (argc > 1 && strcmp(argv[1], "sub") == 0)
        prctl(PR_SET_CHILD_SUBREAPER, 1);
    printf("grandparent: pid=%d\n", getpid());
    fflush(stdout);
    if (fork() == 0) {                          // the middle process
        pid_t mid = getpid();
        if (fork() == 0) {                      // the grandchild
            printf("grandchild : ppid=%d (the middle process)\n", getppid());
            fflush(stdout);
            sleep(1);                           // the middle exits meanwhile
            char comm[64];
            pid_t p = getppid();
            comm_of(p, comm, sizeof comm);
            printf("grandchild : %d is gone, ppid=%d (%s)\n", mid, p, comm);
            fflush(stdout);
            _exit(0);
        }
        usleep(300000);                         // let the grandchild print first
        _exit(0);                               // the middle exits without waiting
    }
    wait(NULL);                                 // reap the middle
    sleep(2);
    printf("grandparent: waitpid(-1, WNOHANG) -> %d\n", waitpid(-1, NULL, WNOHANG));
    return 0;
}
```

---

## Run it, with and without a subreaper

```sh
./orphan | cat
./orphan sub | cat
```

```output
$ ./orphan | cat
grandparent: pid=1430
grandchild : ppid=1432 (the middle process)
grandchild : 1432 is gone, ppid=1124 (Relay(1125))
grandparent: waitpid(-1, WNOHANG) -> -1
$ ./orphan sub | cat
grandparent: pid=1461
grandchild : ppid=1463 (the middle process)
grandchild : 1463 is gone, ppid=1461 (orphan)
grandparent: waitpid(-1, WNOHANG) -> 1464
```

- plain run: the orphan is re-parented to an init-like process (under WSL that is `Relay(...)`; on a normal box `systemd` or `init`), so the grandparent can not reap it (`-1`)
- with `PR_SET_CHILD_SUBREAPER` the **grandparent** adopts it and reaps it with `waitpid`

---

## A tiny shell: fork, exec, wait

```c minish.c
// minish: a tiny shell. Read a line, split it on spaces,
// fork, exec the command in the child, wait in the parent.
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    char line[1024];
    for (;;) {
        printf("minish$ ");
        fflush(stdout);
        if (!fgets(line, sizeof line, stdin)) break;          // end of input

        char* argv[64];
        int argc = 0;
        for (char* w = strtok(line, " \t\n"); w && argc < 63; w = strtok(NULL, " \t\n"))
            argv[argc++] = w;
        argv[argc] = NULL;
        if (argc == 0) continue;
        if (strcmp(argv[0], "exit") == 0) break;              // a builtin

        pid_t pid = fork();
        if (pid < 0) { perror("fork"); continue; }
        if (pid == 0) {                                       // child
            execvp(argv[0], argv);
            fprintf(stderr, "minish: %s: %s\n", argv[0], strerror(errno));
            _exit(127);                                       // exec failed
        }
        int st;                                               // parent
        while (waitpid(pid, &st, 0) < 0 && errno == EINTR) {}
        if (WIFEXITED(st))
            printf("[pid %d exited with %d]\n", pid, WEXITSTATUS(st));
        else if (WIFSIGNALED(st))
            printf("[pid %d killed by signal %d]\n", pid, WTERMSIG(st));
    }
    printf("\n");
    return 0;
}
```

`_exit(127)` after a failed exec: the child must not return into the shell's loop, and must not flush the parent's stdio buffers.

---

## Run minish

The commands come from a file; `sleep 31` is killed from outside after one second. (The PATH line matters only under WSL, where Windows folders on PATH make a missing command fail with `EACCES`.)

```sh
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
printf 'echo hello world\nls -d /etc /nope\nnosuchcmd\nsleep 31\nexit\n' > input.txt
(sleep 1; pkill -f '^sleep 31$') &
./minish < input.txt
```

```output
minish$ hello world
[pid 1478 exited with 0]
minish$ ls: cannot access '/nope': No such file or directory
/etc
[pid 1479 exited with 2]
minish$ minish: nosuchcmd: No such file or directory
[pid 1480 exited with 127]
minish$ [pid 1481 killed by signal 15]
minish$ 
```

- `ls` exits with 2 because one of its arguments failed
- a command that does not exist: `execvp` fails with `ENOENT`, the child exits **127**, like bash
- `sleep` was killed by `SIGTERM` (15), and the shell reports that, not an exit code

---

## The syscalls behind one command

```sh
printf 'true\nexit\n' | strace -f -e trace=clone,clone3,execve,wait4,exit_group ./minish
```

```output
execve("./minish", ["./minish"], 0x7fff3d506a08 /* 22 vars */) = 0
minish$ clone(child_stack=NULL, flags=CLONE_CHILD_CLEARTID|CLONE_CHILD_SETTID|SIGCHLDstrace: Process 1490 attached
, child_tidptr=0x712b4d496a10) = 1490
[pid  1489] wait4(1490,  <unfinished ...>
[pid  1490] execve("/usr/local/sbin/true", ["true"], 0x7ffc7e7a03f8 /* 22 vars */) = -1 ENOENT (No such file or directory)
[pid  1490] execve("/usr/local/bin/true", ["true"], 0x7ffc7e7a03f8 /* 22 vars */) = -1 ENOENT (No such file or directory)
[pid  1490] execve("/usr/sbin/true", ["true"], 0x7ffc7e7a03f8 /* 22 vars */) = -1 ENOENT (No such file or directory)
[pid  1490] execve("/usr/bin/true", ["true"], 0x7ffc7e7a03f8 /* 22 vars */) = 0
[pid  1490] exit_group(0)               = ?
[pid  1490] +++ exited with 0 +++
<... wait4 resumed>[{WIFEXITED(s) && WEXITSTATUS(s) == 0}], 0, NULL) = 1490
--- SIGCHLD {si_signo=SIGCHLD, si_code=CLD_EXITED, si_pid=1490, si_uid=1000, si_status=0, si_utime=0, si_stime=0} ---
[pid 1490 exited with 0]
minish$ 
exit_group(0)                           = ?
+++ exited with 0 +++
```

- glibc's `fork()` is the **`clone`** syscall with `SIGCHLD` as the exit signal
- `execvp` simply tries `execve` in each `PATH` directory until one works
- the parent blocks in `wait4`; the kernel also sends it `SIGCHLD` when the child exits

---

## Cheat sheet

- `fork` returns twice: 0 in the child, the child's PID in the parent
- the child gets a **copy-on-write** copy of memory: cheap to fork, a page is copied on first write
- `fflush(stdout)` before `fork`, and use `_exit` in a child that must not flush or run atexit handlers
- `exec` replaces the program, keeps the process (PID, fds without close-on-exec)
- always `wait` for your children, or they stay as **zombies**; decode the status with the `W*` macros
- orphans are adopted by init, or by the nearest **subreaper** (`PR_SET_CHILD_SUBREAPER`)
- a shell is just: read, `fork`, `execvp` in the child, `waitpid` in the parent; 127 = exec failed

Next: **linux04**, signals.
