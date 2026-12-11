## What you need

A Linux shell with `gcc`, `strace` and `gdb`. These outputs are from **gcc 13.3**, **strace 6.8** and **gdb 15.1** on Ubuntu 24.04 under WSL 2:

```output
6.18.33.2-microsoft-standard-WSL2
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Put the `.c` files from the next slides in one folder and build them all:

```sh
for p in defaults handler eintr unsafe unsafe2 mask naive graceful; do
    gcc -O2 -Wall -Wno-unused-result $p.c -o $p -pthread || exit 1
done
```

PIDs and counts differ on every run.

---

## Signal numbers

```sh
bash -c "kill -l" | head -4
```

```output
 1) SIGHUP	 2) SIGINT	 3) SIGQUIT	 4) SIGILL	 5) SIGTRAP
 6) SIGABRT	 7) SIGBUS	 8) SIGFPE	 9) SIGKILL	10) SIGUSR1
11) SIGSEGV	12) SIGUSR2	13) SIGPIPE	14) SIGALRM	15) SIGTERM
16) SIGSTKFLT	17) SIGCHLD	18) SIGCONT	19) SIGSTOP	20) SIGTSTP
```

A signal is just a small number the kernel delivers to a process. With no handler, the **default action** runs: terminate, terminate with core, ignore, stop or continue.

---

## Default actions: three ways to die

```c defaults.c
// linux04: what the default action does. Three children die three ways;
// the parent decodes each wait status.
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

static void report(const char* what, pid_t pid) {
    int st;
    waitpid(pid, &st, 0);
    if (WIFSIGNALED(st))
        printf("%-26s killed by signal %2d (%s)%s\n", what, WTERMSIG(st),
               sigabbrev_np(WTERMSIG(st)), WCOREDUMP(st) ? ", core dumped" : "");
    else
        printf("%-26s exited with %d\n", what, WEXITSTATUS(st));
}

int main(void) {
    struct rlimit no_core = {0, 0};
    setrlimit(RLIMIT_CORE, &no_core);          // keep the demo directory clean

    pid_t a = fork();
    if (a == 0) { pause(); _exit(0); }         // waits forever
    usleep(100000);
    kill(a, SIGTERM);
    report("child 1: SIGTERM", a);

    pid_t b = fork();
    if (b == 0) { volatile int* p = NULL; *p = 1; _exit(0); }
    report("child 2: *NULL = 1", b);

    int fd[2];
    pipe(fd);
    pid_t c = fork();
    if (c == 0) { close(fd[0]); write(fd[1], "x", 1); _exit(0); }
    close(fd[0]);
    close(fd[1]);
    report("child 3: write, no reader", c);
    return 0;
}
```

---

## Run it, and see what the shell reports

```sh
./defaults
sleep 100 & pid=$!
kill -TERM $pid; wait $pid; echo "shell: exit status $?"
```

```output
child 1: SIGTERM           killed by signal 15 (TERM)
child 2: *NULL = 1         killed by signal 11 (SEGV), core dumped
child 3: write, no reader  killed by signal 13 (PIPE)
Terminated
shell: exit status 143
```

- `SIGTERM` and `SIGPIPE` terminate; `SIGSEGV` terminates **with a core dump**
- `core dumped` despite the 0 limit: here `core_pattern` is a pipe to a crash helper, and the kernel does not apply the size limit to pipes
- the shell reports death by signal N as exit status **128 + N**: 143 = 128 + 15

---

## A handler with sigaction

```c handler.c
// linux04: a handler installed with sigaction and SA_SIGINFO. The handler only
// stores what it was told; main prints it (printf is not async-signal-safe).
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static volatile sig_atomic_t got_sig, got_pid;

static void on_signal(int sig, siginfo_t* si, void* ctx) {
    (void)ctx;
    got_sig = sig;
    got_pid = si->si_pid;
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_sigaction = on_signal;
    sa.sa_flags = SA_SIGINFO;
    sigemptyset(&sa.sa_mask);
    sigaction(SIGUSR1, &sa, NULL);

    printf("my pid is %d, sending myself SIGUSR1\n", getpid());
    fflush(stdout);
    kill(getpid(), SIGUSR1);
    printf("back in main: handler saw signal %d (%s) from pid %d\n",
           (int)got_sig, sigabbrev_np(got_sig), (int)got_pid);
    return 0;
}
```

```sh
./handler
strace -e trace=rt_sigaction,kill,rt_sigreturn ./handler 2>&1 | grep -v '^my pid\|^back in'
```

```output
my pid is 1560, sending myself SIGUSR1
back in main: handler saw signal 10 (USR1) from pid 1560
rt_sigaction(SIGUSR1, {sa_handler=0x6190f92d0320, sa_mask=[], sa_flags=SA_RESTORER|SA_SIGINFO, sa_restorer=0x74d7c5645330}, NULL, 8) = 0
kill(1566, SIGUSR1)                     = 0
--- SIGUSR1 {si_signo=SIGUSR1, si_code=SI_USER, si_pid=1566, si_uid=1000} ---
rt_sigreturn({mask=[]})                 = 0
+++ exited with 0 +++
```

- `SA_SIGINFO` gives the handler a `siginfo_t`: here the sender's PID, which is ourselves
- glibc adds `SA_RESTORER`: when the handler returns, it lands in a stub that calls **`rt_sigreturn`**, and the kernel restores the interrupted state

---

## EINTR and SA_RESTART

```c eintr.c
// linux04: a signal arrives while read() is blocked. Without SA_RESTART the
// read fails with EINTR; with SA_RESTART the kernel restarts it.
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/time.h>
#include <unistd.h>

static int fds[2];
static volatile sig_atomic_t ticks;

static void on_alarm(int sig) {
    (void)sig;
    int saved = errno;                         // write() may change errno
    if (++ticks == 3)
        write(fds[1], "!", 1);                 // write is async-signal-safe
    errno = saved;
}

static void run(int flags, const char* name) {
    pipe(fds);
    ticks = 0;
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_alarm;
    sa.sa_flags = flags;
    sigaction(SIGALRM, &sa, NULL);
    struct itimerval it = {{0, 200000}, {0, 200000}};    // every 0.2 s
    setitimer(ITIMER_REAL, &it, NULL);

    char c;
    ssize_t n = read(fds[0], &c, 1);           // nothing to read yet: blocks
    int e = errno;
    struct itimerval off = {{0, 0}, {0, 0}};
    setitimer(ITIMER_REAL, &off, NULL);
    if (n < 0)
        printf("%-15s read returned %zd, errno=%s (%s) after %d signal(s)\n",
               name, n, e == EINTR ? "EINTR" : "?", strerror(e), (int)ticks);
    else
        printf("%-15s read returned %zd ('%c') after %d signal(s)\n", name, n, c, (int)ticks);
    close(fds[0]);
    close(fds[1]);
}

int main(void) {
    run(0, "no SA_RESTART:");
    run(SA_RESTART, "SA_RESTART:");
    return 0;
}
```

```sh
./eintr
```

```output
no SA_RESTART:  read returned -1, errno=EINTR (Interrupted system call) after 1 signal(s)
SA_RESTART:     read returned 1 ('!') after 3 signal(s)
```

- without `SA_RESTART`, the **first** signal makes the blocked `read` fail with `EINTR`
- with it, the kernel restarts `read` after each handler, until the third one writes a byte

---

## malloc in a handler: the experiment

```c unsafe.c
// linux04: why malloc in a signal handler is wrong. main allocates in a loop,
// a timer interrupts it thousands of times a second, and the handler
// allocates too. If the signal lands while main holds malloc's arena lock,
// the handler waits for a lock its own thread holds: deadlock.
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>

static volatile sig_atomic_t handled;

static void on_alarm(int sig) {
    (void)sig;
    void* q = malloc(5000);                    // NOT async-signal-safe
    free(q);
    handled++;
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_alarm;
    sigaction(SIGALRM, &sa, NULL);
    struct itimerval it = {{0, 50}, {0, 50}};  // as often as the kernel allows
    setitimer(ITIMER_REAL, &it, NULL);

    for (unsigned long i = 1;; ++i) {
        void* p = malloc(4096 + (i % 64) * 16); // above the tcache limit: takes the lock
        free(p);
        if (i % 2000000 == 0) {
            printf("%lu allocations, %d signals handled\n", i, (int)handled);
            fflush(stdout);
        }
    }
}
```

`unsafe2.c` (next slide) is the same program plus one idle thread.

---

## Single-threaded: it "works"

```sh
timeout 3 ./unsafe | tail -1; echo "exit status $? (of tail; unsafe was stopped by timeout)"
for i in 1 2 3; do
    timeout -s INT 3 gdb -q -batch -ex run -ex bt ./unsafe 2>&1 | grep -E '^#|SIGINT|SIGABRT|Fatal' | sed -E 's/ \(av=.*| \(assertion=.*//' | cut -c1-100
    echo "=== gdb run $i done"
done
```

```output
128000000 allocations, 57240 signals handled
exit status 0 (of tail; unsafe was stopped by timeout)
Program received signal SIGINT, Interrupt.
#0  0x00005555555552e0 in on_alarm ()
#1  <signal handler called>
#2  0x00007ffff7cab7a8 in _int_malloc
#3  0x00007ffff7cad8d2 in __GI___libc_malloc (bytes=<optimized out>) at ./malloc/malloc.c:3328
#4  0x00005555555551a6 in main ()
=== gdb run 1 done
Program received signal SIGINT, Interrupt.
#0  0x00005555555552e0 in on_alarm ()
#1  <signal handler called>
#2  0x00007ffff7caac01 in _int_free_maybe_consolidate
#3  0x00007ffff7cade8e in __GI___libc_free (mem=0x55555555a2b0) at ./malloc/malloc.c:3398
#4  0x00005555555551ae in main ()
=== gdb run 2 done
Program received signal SIGINT, Interrupt.
#0  0x00005555555552e0 in on_alarm ()
#1  <signal handler called>
#2  0x00007ffff7cabd9f in _int_malloc
#3  0x00007ffff7cad8d2 in __GI___libc_malloc (bytes=<optimized out>) at ./malloc/malloc.c:3328
#4  0x00005555555551a6 in main ()
=== gdb run 3 done
```

- with one thread glibc skips the arena lock, so it does not hang: tens of thousands of signals handled
- but every backtrace shows the handler running **in the middle of** `malloc` or `free` in main: undefined behaviour that just happened not to crash

---

## One idle thread: deadlock

```c unsafe2.c
// linux04: unsafe.c plus one idle thread. Once a second thread exists, glibc's
// malloc really takes the arena lock, and a handler that calls malloc while
// main holds that lock waits for its own thread forever.
#include <pthread.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
#include <unistd.h>

static volatile sig_atomic_t handled;

static void on_alarm(int sig) {
    (void)sig;
    void* q = malloc(5000);                    // NOT async-signal-safe
    free(q);
    handled++;
}

static void* idle(void* arg) {
    (void)arg;
    for (;;) pause();
    return NULL;
}

int main(void) {
    sigset_t all;
    sigfillset(&all);
    pthread_sigmask(SIG_BLOCK, &all, NULL);    // the idle thread inherits this mask
    pthread_t t;
    pthread_create(&t, NULL, idle, NULL);
    pthread_sigmask(SIG_UNBLOCK, &all, NULL);  // main takes the signals

    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_alarm;
    sigaction(SIGALRM, &sa, NULL);
    struct itimerval it = {{0, 50}, {0, 50}};
    setitimer(ITIMER_REAL, &it, NULL);

    for (unsigned long i = 1;; ++i) {
        void* p = malloc(4096 + (i % 64) * 16);
        free(p);
        if (i % 2000000 == 0) {
            printf("%lu allocations, %d signals handled\n", i, (int)handled);
            fflush(stdout);
        }
    }
}
```

---

## The thread waits for itself

```sh
timeout 10 ./unsafe2; echo "exit status $? (124 = killed by timeout)"
timeout -s INT 6 gdb -q -batch -ex run -ex bt ./unsafe2 2>&1 | grep -E '^#|SIGINT' | head -12
```

```output
exit status 124 (124 = killed by timeout)
Thread 1 "unsafe2" received signal SIGINT, Interrupt.
#0  futex_wait (private=0, expected=2, futex_word=0x7ffff7e04ac0 <main_arena>) at ../sysdeps/nptl/futex-internal.h:146
#1  __GI___lll_lock_wait_private (futex=futex@entry=0x7ffff7e04ac0 <main_arena>) at ./nptl/lowlevellock.c:34
#2  0x00007ffff7cada00 in __GI___libc_malloc (bytes=5000) at ./malloc/malloc.c:3334
#3  0x00005555555553c2 in on_alarm ()
#4  <signal handler called>
#5  0x00007ffff7caaeb0 in _int_free_maybe_consolidate (av=<optimized out>, size=<optimized out>) at ./malloc/malloc.c:4798
#6  0x00007ffff7cab4fa in _int_free (av=0x7ffff7e04ac0 <main_arena>, p=<optimized out>, have_lock=<optimized out>) at ./malloc/malloc.c:4646
#7  0x00007ffff7cade8e in __GI___libc_free (mem=0x5555555593c0) at ./malloc/malloc.c:3398
#8  0x000055555555527e in main ()
```

- it printed **nothing** and was killed by `timeout` (124)
- frames 5 to 8: main was inside `free`, holding the `main_arena` lock
- frames 0 to 3: the handler's `malloc` waits on that same lock, held by its own thread: **forever**

---

## Masks: blocked signals wait, standard ones do not queue

```c mask.c
// linux04: blocking, pending, and why standard signals do not queue.
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static volatile sig_atomic_t n_usr1, n_rt;

static void on_sig(int sig) {
    if (sig == SIGUSR1) n_usr1++;
    else n_rt++;
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_sig;
    sigaction(SIGUSR1, &sa, NULL);
    sigaction(SIGRTMIN, &sa, NULL);

    sigset_t block, pending;
    sigemptyset(&block);
    sigaddset(&block, SIGUSR1);
    sigaddset(&block, SIGRTMIN);
    sigprocmask(SIG_BLOCK, &block, NULL);      // nothing gets through now

    for (int i = 0; i < 3; ++i) {
        kill(getpid(), SIGUSR1);
        kill(getpid(), SIGRTMIN);
    }
    sigpending(&pending);
    printf("sent 3 x SIGUSR1 and 3 x SIGRTMIN (%d) while blocked\n", SIGRTMIN);
    printf("pending: SIGUSR1=%d SIGRTMIN=%d, handled so far: %d and %d\n",
           sigismember(&pending, SIGUSR1), sigismember(&pending, SIGRTMIN),
           (int)n_usr1, (int)n_rt);

    sigprocmask(SIG_UNBLOCK, &block, NULL);    // pending signals delivered here
    printf("after unblocking: SIGUSR1 handled %d time(s), SIGRTMIN handled %d time(s)\n",
           (int)n_usr1, (int)n_rt);
    return 0;
}
```

```sh
./mask
```

```output
sent 3 x SIGUSR1 and 3 x SIGRTMIN (34) while blocked
pending: SIGUSR1=1 SIGRTMIN=1, handled so far: 0 and 0
after unblocking: SIGUSR1 handled 1 time(s), SIGRTMIN handled 3 time(s)
```

- while blocked, both are **pending** and no handler runs
- a standard signal is one pending **bit**: three `SIGUSR1`s collapse into one
- real-time signals **queue**: all three `SIGRTMIN`s are delivered

---

## Shutdown, the naive way

```c naive.c
// linux04: a worker with no shutdown handling. It writes one record every
// 100 ms through stdio. SIGTERM's default action kills it on the spot.
#include <stdio.h>
#include <unistd.h>

int main(void) {
    FILE* log = fopen("naive.log", "w");
    for (int i = 1;; ++i) {
        fprintf(log, "record %d\n", i);        // sits in a 4 KiB stdio buffer
        usleep(100000);
    }
}
```

```sh
rm -f naive.log graceful.log
./naive & pid=$!
sleep 1; kill -TERM $pid; wait $pid; echo "exit status $?"
wc -c naive.log
```

```output
Terminated
exit status 143
0 naive.log
```

About ten records were "written", but they were still in the stdio buffer when `SIGTERM` killed the process: the log is **empty**.

---

## Shutdown with signalfd

```c graceful.c
// linux04: the same worker, shut down cleanly. SIGTERM and SIGINT are blocked
// and read from a signalfd, so they arrive as data in the main loop, never
// in the middle of other code. On a signal: finish the current record, flush,
// remove the pid file, exit 0.
#define _GNU_SOURCE
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/signalfd.h>
#include <unistd.h>

int main(void) {
    sigset_t mask;
    sigemptyset(&mask);
    sigaddset(&mask, SIGTERM);
    sigaddset(&mask, SIGINT);
    sigprocmask(SIG_BLOCK, &mask, NULL);       // 1. no default action any more
    int sfd = signalfd(-1, &mask, SFD_CLOEXEC); // 2. signals become readable

    FILE* pidf = fopen("graceful.pid", "w");
    fprintf(pidf, "%d\n", getpid());
    fclose(pidf);

    FILE* log = fopen("graceful.log", "w");
    int i = 0;
    for (;;) {
        fprintf(log, "record %d\n", ++i);
        struct pollfd p = {sfd, POLLIN, 0};
        if (poll(&p, 1, 100) == 1) {           // 3. tick every 100 ms, or a signal
            struct signalfd_siginfo si;
            read(sfd, &si, sizeof si);
            fprintf(log, "got %s from pid %u after %d records: shutting down\n",
                    sigabbrev_np(si.ssi_signo), si.ssi_pid, i);
            break;
        }
    }
    fclose(log);                               // 4. flush everything
    unlink("graceful.pid");                    // 5. clean up
    printf("sizeof(struct signalfd_siginfo) = %zu\n", sizeof(struct signalfd_siginfo));
    return 0;                                  // 6. exit status 0
}
```

---

## Run it

```sh
./graceful & pid=$!
sleep 1; cat graceful.pid; kill -TERM $pid; wait $pid; echo "exit status $?"
wc -l graceful.log; tail -2 graceful.log; ls graceful.pid 2>&1
```

```output
2418
sizeof(struct signalfd_siginfo) = 128
exit status 0
11 graceful.log
record 10
got TERM from pid 1505 after 10 records: shutting down
ls: cannot access 'graceful.pid': No such file or directory
```

- `SIGTERM` arrived as a 128-byte record on the signalfd, in the main loop, never in the middle of other code
- all ten records plus the shutdown line reached the log, the pid file is gone, and the exit status is **0**
- `ssi_pid` names the sender: here the shell that ran `kill`

---

## Cheat sheet

- a signal is a number; with no handler the **default action** runs (terminate, core, ignore, stop)
- a shell reports death by signal N as exit status **128 + N**
- install handlers with **`sigaction`**; decide on `SA_RESTART`, or handle `EINTR` everywhere
- a handler may only call **async-signal-safe** functions: no `malloc`, no `printf`, no locks
- safe pattern: set a `volatile sig_atomic_t` flag, or write a byte to a pipe, and do the work in main
- blocked signals stay **pending**; standard signals do not queue, real-time ones do
- for clean shutdown: block `SIGTERM`/`SIGINT`, read them from a **signalfd**, flush, clean up, exit 0

Next: **linux05**, pipes, FIFOs and IPC.
