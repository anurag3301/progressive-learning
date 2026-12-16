<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

A Linux machine with `gcc` and `strace`. These outputs come from a small VPS: Ubuntu 24.04, **kernel 6.8**, **gcc 13.3**, **glibc 2.39** (x86-64). epoll is Linux-only.

```sh
uname -r
gcc --version | head -1
ldd --version | head -1
```

```output
6.8.0-31-generic
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
ldd (Ubuntu GLIBC 2.39-0ubuntu8.12) 2.39
```

Timings and inode numbers will differ on your machine.

---

## The problem: blocking reads in a fixed order

```c blocking.c
// blocking.c: the problem. Read two pipes in a fixed order with blocking read():
// pipe B has data after 0.1 s, but we sit in read(A) until A gets data at 1 s.
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static void writer(int fd, int delay_ms, const char *msg) {
    if (fork() == 0) {
        usleep(delay_ms * 1000);
        if (write(fd, msg, strlen(msg)) < 0) _exit(1);
        _exit(0);
    }
}

int main(void) {
    int a[2], b[2];
    if (pipe(a) < 0 || pipe(b) < 0) return 1;
    double t0 = ms();
    writer(a[1], 1000, "slow A");
    writer(b[1], 100, "fast B");
    char buf[64];
    ssize_t n = read(a[0], buf, sizeof buf);      // blocks for about 1 s
    printf("%7.1f ms  read A: %.*s\n", ms() - t0, (int)n, buf);
    n = read(b[0], buf, sizeof buf);              // was ready since 0.1 s
    printf("%7.1f ms  read B: %.*s   (it was ready at ~100 ms)\n", ms() - t0, (int)n, buf);
    while (wait(NULL) > 0) {}
    return 0;
}
```

```sh
gcc -O2 -Wall blocking.c -o blocking
./blocking
```

```output
 1000.5 ms  read A: slow A
 1000.6 ms  read B: fast B   (it was ready at ~100 ms)
```

- B had data after about 100 ms, but the program sat in `read(A)` until 1 s.

---

## One question, three interfaces

Three pipes; pipes 2 and 3 hold one byte each. Which read ends are readable right now?

```c three_apis.c
// three_apis.c: the same question asked three ways. Three pipes, two of them
// have data: which read ends are readable right now? (timeout 0 = just look)
#include <poll.h>
#include <stdio.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/select.h>
#include <unistd.h>

#define N 3
static int rd[N];

static void with_select(void) {
    fd_set set;
    FD_ZERO(&set);                       // rebuilt before every call
    int maxfd = -1;
    for (int i = 0; i < N; i++) {
        FD_SET(rd[i], &set);
        if (rd[i] > maxfd) maxfd = rd[i];
    }
    struct timeval tv = {0, 0};
    int n = select(maxfd + 1, &set, NULL, NULL, &tv);   // kernel overwrites set
    printf("select: %d ready:", n);
    for (int i = 0; i < N; i++)          // scan every fd to find the ready ones
        if (FD_ISSET(rd[i], &set)) printf(" fd %d", rd[i]);
    printf("\n");
}

static void with_poll(void) {
    struct pollfd p[N];
    for (int i = 0; i < N; i++)
        p[i] = (struct pollfd){.fd = rd[i], .events = POLLIN};
    int n = poll(p, N, 0);               // kernel fills in p[i].revents
    printf("poll:   %d ready:", n);
    for (int i = 0; i < N; i++)
        if (p[i].revents & POLLIN) printf(" fd %d", p[i].fd);
    printf("\n");
}

static void with_epoll(void) {
    int ep = epoll_create1(EPOLL_CLOEXEC);
    for (int i = 0; i < N; i++) {        // register once
        struct epoll_event ev = {.events = EPOLLIN, .data.fd = rd[i]};
        epoll_ctl(ep, EPOLL_CTL_ADD, rd[i], &ev);
    }
    struct epoll_event out[N];
    int n = epoll_wait(ep, out, N, 0);   // returns only the ready ones
    printf("epoll:  %d ready:", n);
    for (int i = 0; i < n; i++) printf(" fd %d", out[i].data.fd);
    printf("\n");
    close(ep);
}

int main(void) {
    for (int i = 0; i < N; i++) {
        int p[2];
        if (pipe(p) < 0) return 1;
        rd[i] = p[0];
        if (i > 0 && write(p[1], "x", 1) != 1) return 1;  // pipes 1, 2 get a byte
    }
    with_select();
    with_poll();
    with_epoll();
    return 0;
}
```

---

## Three interfaces: same answer

```sh
gcc -O2 -Wall three_apis.c -o three_apis
./three_apis
```

```output
select: 2 ready: fd 5 fd 7
poll:   2 ready: fd 5 fd 7
epoll:  2 ready: fd 5 fd 7
```

- `select` rebuilds a bitmap every call and you scan every fd with `FD_ISSET`.
- `poll` takes an array; the kernel fills `revents`, you still scan all of it.
- `epoll_wait` returns only the ready entries: the loop runs over `n`, not `N`.

---

## select and FD_SETSIZE

```c fdsetsize.c
// fdsetsize.c: select() cannot watch fd numbers >= FD_SETSIZE (1024). poll() can.
#include <fcntl.h>
#include <poll.h>
#include <stdio.h>
#include <sys/resource.h>
#include <sys/select.h>
#include <unistd.h>

int main(void) {
    struct rlimit rl;                         // the soft limit is often 1024: raise it
    getrlimit(RLIMIT_NOFILE, &rl);
    if (rl.rlim_cur < 2048 && rl.rlim_max >= 2048) {
        rl.rlim_cur = 2048;
        setrlimit(RLIMIT_NOFILE, &rl);
    }
    int p[2];
    if (pipe(p) < 0 || write(p[1], "x", 1) != 1) return 1;
    int fd = fcntl(p[0], F_DUPFD, 1100);      // a copy of the read end, numbered >= 1100
    printf("FD_SETSIZE = %d, our fd = %d\n", FD_SETSIZE, fd);

    struct pollfd pfd = {.fd = fd, .events = POLLIN};
    int n = poll(&pfd, 1, 0);
    printf("poll() on fd %d: returned %d, POLLIN set: %d\n", fd, n, (pfd.revents & POLLIN) != 0);
    fflush(stdout);

    fd_set set;
    FD_ZERO(&set);
    FD_SET(fd, &set);                         // writes past the end of the 1024-bit set
    printf("not reached when _FORTIFY_SOURCE is on\n");
    return 0;
}
```

```sh
gcc -O2 -Wall fdsetsize.c -o fdsetsize
./fdsetsize; echo exit status $?
```

```output
FD_SETSIZE = 1024, our fd = 1100
poll() on fd 1100: returned 1, POLLIN set: 1
*** bit out of range 0 - FD_SETSIZE on fd_set ***: terminated
Aborted (core dumped)
exit status 134
```

- `poll` handles fd 1100 fine. `FD_SET` on it writes past the 1024-bit `fd_set`; Ubuntu's default `_FORTIFY_SOURCE` makes glibc abort instead of corrupting memory.

---

## One thread, many pipes: the code

Four writer processes send three messages each at different times; one thread serves them all with epoll.

```c epoll_pipes.c
// epoll_pipes.c: one thread serving many pipes. Four writer processes send three
// messages each, at different times; the parent handles whatever is ready, in
// the order it becomes ready, and drops each pipe when its writer is gone.
#include <stdio.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define NPIPES 4
#define NMSG 3
static struct timespec t0;

static double ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (t.tv_sec - t0.tv_sec) * 1e3 + (t.tv_nsec - t0.tv_nsec) / 1e6;
}

static void child(int i, int wfd) {
    for (int k = 0; k < NMSG; k++) {
        // message k of child i is due at (4k + i) * 25 ms: all due times differ
        long due = (4 * k + i) * 25L * 1000000L + 10000000L;
        struct timespec at = {t0.tv_sec + (t0.tv_nsec + due) / 1000000000L,
                              (t0.tv_nsec + due) % 1000000000L};
        clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &at, NULL);
        char msg[32];
        int len = snprintf(msg, sizeof msg, "msg %d from child %d", k, i);
        if (write(wfd, msg, len) != len) _exit(1);
    }
    _exit(0);                       // closing the write end: the reader sees EOF
}

static void show_fdinfo(int ep) {
    char path[64], line[256];
    snprintf(path, sizeof path, "/proc/self/fdinfo/%d", ep);
    FILE *f = fopen(path, "r");
    while (fgets(line, sizeof line, f))
        if (strncmp(line, "tfd:", 4) == 0) printf("  %s", line);
    fclose(f);
}

int main(void) {
    clock_gettime(CLOCK_MONOTONIC, &t0);
    int ep = epoll_create1(EPOLL_CLOEXEC);
    for (int i = 0; i < NPIPES; i++) {
        int p[2];
        if (pipe(p) < 0) return 1;
        if (fork() == 0) {
            close(p[0]);
            child(i, p[1]);
        }
        close(p[1]);                // keep only the read end in the parent
        struct epoll_event ev = {.events = EPOLLIN, .data.fd = p[0]};
        epoll_ctl(ep, EPOLL_CTL_ADD, p[0], &ev);
    }
    printf("epoll fd %d watches (from /proc/self/fdinfo):\n", ep);
    show_fdinfo(ep);

    int open = NPIPES, waits = 0;
    while (open > 0) {
        struct epoll_event evs[8];
        int n = epoll_wait(ep, evs, 8, -1);           // sleep until something is ready
        waits++;
        for (int j = 0; j < n; j++) {
            int fd = evs[j].data.fd;
            char buf[128];
            ssize_t r = read(fd, buf, sizeof buf);
            const char *what = evs[j].events & EPOLLHUP
                ? (evs[j].events & EPOLLIN ? "IN|HUP" : "HUP") : "IN";
            if (r > 0) {
                printf("%6.1f ms  fd %d  %-6s  %.*s\n", ms(), fd, what, (int)r, buf);
            } else {                                  // r == 0: writer closed, EOF
                printf("%6.1f ms  fd %d  %-6s  EOF, removed\n", ms(), fd, what);
                epoll_ctl(ep, EPOLL_CTL_DEL, fd, NULL);
                close(fd);
                open--;
            }
        }
    }
    printf("%d epoll_wait calls, 1 thread, %d pipes\n", waits, NPIPES);
    while (wait(NULL) > 0) {}
    return 0;
}
```

---

## One thread, many pipes: the run

```sh
gcc -O2 -Wall epoll_pipes.c -o epoll_pipes
./epoll_pipes
```

```output
epoll fd 3 watches (from /proc/self/fdinfo):
  tfd:        4 events:       19 data:                4  pos:0 ino:28446a sdev:e
  tfd:        7 events:       19 data:                7  pos:0 ino:28446d sdev:e
  tfd:        5 events:       19 data:                5  pos:0 ino:28446b sdev:e
  tfd:        6 events:       19 data:                6  pos:0 ino:28446c sdev:e
  10.3 ms  fd 4  IN      msg 0 from child 0
  35.3 ms  fd 5  IN      msg 0 from child 1
  60.3 ms  fd 6  IN      msg 0 from child 2
  85.3 ms  fd 7  IN      msg 0 from child 3
 110.3 ms  fd 4  IN      msg 1 from child 0
 135.2 ms  fd 5  IN      msg 1 from child 1
 160.4 ms  fd 6  IN      msg 1 from child 2
 185.2 ms  fd 7  IN      msg 1 from child 3
 210.2 ms  fd 4  IN      msg 2 from child 0
 210.4 ms  fd 4  HUP     EOF, removed
 235.2 ms  fd 5  IN      msg 2 from child 1
 235.3 ms  fd 5  HUP     EOF, removed
 260.2 ms  fd 6  IN      msg 2 from child 2
 260.3 ms  fd 6  HUP     EOF, removed
 285.2 ms  fd 7  IN      msg 2 from child 3
 285.4 ms  fd 7  HUP     EOF, removed
16 epoll_wait calls, 1 thread, 4 pipes
```

- The `tfd:` lines come from `/proc/self/fdinfo/<epfd>`: one per watched fd. `events: 19` is hex: `EPOLLIN | EPOLLERR | EPOLLHUP`; the kernel always adds the last two.
- Messages are handled in time order across all four pipes; EOF (read returns 0) removes a pipe.

---

## The system calls

```sh
strace -e trace=epoll_create1,epoll_ctl,epoll_wait,epoll_pwait ./epoll_pipes 2>&1 >/dev/null | head -8
```

```output
epoll_create1(EPOLL_CLOEXEC)            = 3
epoll_ctl(3, EPOLL_CTL_ADD, 4, {events=EPOLLIN, data={u32=4, u64=4}}) = 0
epoll_ctl(3, EPOLL_CTL_ADD, 5, {events=EPOLLIN, data={u32=5, u64=5}}) = 0
epoll_ctl(3, EPOLL_CTL_ADD, 6, {events=EPOLLIN, data={u32=6, u64=6}}) = 0
epoll_ctl(3, EPOLL_CTL_ADD, 7, {events=EPOLLIN, data={u32=7, u64=7}}) = 0
epoll_wait(3, [{events=EPOLLIN, data={u32=4, u64=4}}], 8, -1) = 1
epoll_wait(3, [{events=EPOLLIN, data={u32=5, u64=5}}], 8, -1) = 1
epoll_wait(3, [{events=EPOLLIN, data={u32=6, u64=6}}], 8, -1) = 1
```

- Registration happens once (`EPOLL_CTL_ADD`); the loop only calls `epoll_wait`, which copies back just the ready entries with our `data` field.

---

## Level- vs edge-triggered

```c lt_et.c
// lt_et.c: level- vs edge-triggered epoll on one pipe. Write 10 bytes, then
// read at most 4 bytes per wakeup and see which wakeups we get.
#define _GNU_SOURCE                 // for pipe2()
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <sys/epoll.h>
#include <sys/ioctl.h>
#include <unistd.h>

static void run(const char *name, unsigned flags, int drain) {
    int p[2];
    if (pipe2(p, drain ? O_NONBLOCK : 0) < 0) return;
    int ep = epoll_create1(0);
    struct epoll_event ev = {.events = EPOLLIN | flags, .data.fd = p[0]};
    epoll_ctl(ep, EPOLL_CTL_ADD, p[0], &ev);
    if (write(p[1], "0123456789", 10) != 10) return;
    printf("%s\n", name);
    for (int i = 1; i <= 4; i++) {
        struct epoll_event out;
        if (epoll_wait(ep, &out, 1, 100) == 0) {      // 100 ms timeout
            int left;
            ioctl(p[0], FIONREAD, &left);
            printf("  wait %d: timeout, %d bytes still in the pipe\n", i, left);
            break;
        }
        printf("  wait %d: ready, read", i);
        char buf[4];
        ssize_t n;
        do {
            n = read(p[0], buf, sizeof buf);
            if (n > 0) printf(" \"%.*s\"", (int)n, buf);
        } while (drain && n > 0);                     // drain: read until EAGAIN
        if (drain && n < 0 && errno == EAGAIN) printf(" EAGAIN");
        printf("\n");
    }
    close(p[0]);
    close(p[1]);
    close(ep);
}

int main(void) {
    run("level-triggered (default):", 0, 0);
    run("edge-triggered (EPOLLET), one read per wakeup:", EPOLLET, 0);
    run("edge-triggered, non-blocking, read until EAGAIN:", EPOLLET, 1);
    return 0;
}
```

---

## Level- vs edge-triggered: the run

```sh
gcc -O2 -Wall lt_et.c -o lt_et
./lt_et
```

```output
level-triggered (default):
  wait 1: ready, read "0123"
  wait 2: ready, read "4567"
  wait 3: ready, read "89"
  wait 4: timeout, 0 bytes still in the pipe
edge-triggered (EPOLLET), one read per wakeup:
  wait 1: ready, read "0123"
  wait 2: timeout, 6 bytes still in the pipe
edge-triggered, non-blocking, read until EAGAIN:
  wait 1: ready, read "0123" "4567" "89" EAGAIN
  wait 2: timeout, 0 bytes still in the pipe
```

- Level-triggered reports the fd while data remains.
- Edge-triggered reports a change: after one partial read, 6 bytes are stranded and the next wait times out.
- The fix from `epoll(7)`: non-blocking fd, and read until `EAGAIN` on every event.

---

## The close/dup trap

```c dup_gotcha.c
// dup_gotcha.c: epoll watches the open file description, not just the fd number.
// Closing a registered fd does not remove it while a dup() of it is still open.
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/epoll.h>
#include <unistd.h>

int main(void) {
    int p[2];
    if (pipe(p) < 0) return 1;
    int ep = epoll_create1(0);
    struct epoll_event ev = {.events = EPOLLIN, .data.fd = p[0]};
    epoll_ctl(ep, EPOLL_CTL_ADD, p[0], &ev);

    int copy = dup(p[0]);                   // e.g. a library dup()s it, or we fork
    close(p[0]);                            // "we are done with this fd"
    printf("registered fd %d, dup'ed it to fd %d, closed fd %d\n", p[0], copy, p[0]);

    if (write(p[1], "x", 1) != 1) return 1;
    struct epoll_event out;
    int n = epoll_wait(ep, &out, 1, 100);
    printf("epoll_wait: %d event(s), for fd %d (already closed!)\n", n, out.data.fd);

    int r = epoll_ctl(ep, EPOLL_CTL_DEL, p[0], NULL);
    printf("EPOLL_CTL_DEL fd %d: %d (%s)\n", p[0], r, r ? strerror(errno) : "ok");

    close(copy);                            // last reference gone
    n = epoll_wait(ep, &out, 1, 100);
    printf("after closing fd %d too: %d event(s)\n", copy, n);
    return 0;
}
```

```sh
gcc -O2 -Wall dup_gotcha.c -o dup_gotcha
./dup_gotcha
```

```output
registered fd 3, dup'ed it to fd 6, closed fd 3
epoll_wait: 1 event(s), for fd 3 (already closed!)
EPOLL_CTL_DEL fd 3: -1 (Bad file descriptor)
after closing fd 6 too: 0 event(s)
```

- epoll keys its entries on fd number plus open file description; a live `dup` (or a `fork`) keeps the entry alive after `close`. Call `EPOLL_CTL_DEL` before `close`.

---

## Scaling: poll vs epoll

```c scale.c
// scale.c: the cost of one "what is ready?" call when N pipes are watched and
// only one of them has data. poll() scans all N every call; epoll_wait() does not.
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/epoll.h>
#include <sys/resource.h>
#include <time.h>
#include <unistd.h>

#define CALLS 2000

static double now_us(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e6 + t.tv_nsec / 1e3;
}

int main(void) {
    struct rlimit rl;                         // 10000 pipes need 20000 fds
    getrlimit(RLIMIT_NOFILE, &rl);
    if (rl.rlim_cur < 25000 && rl.rlim_max >= 25000) {
        rl.rlim_cur = 25000;
        setrlimit(RLIMIT_NOFILE, &rl);
    }
    printf("%6s  %14s  %16s  %14s\n", "N", "poll us/call", "epoll_wait us/call", "epoll_ctl ADD us");
    for (int N = 10; N <= 10000; N *= 10) {
        int *rd = malloc(N * sizeof *rd), *wr = malloc(N * sizeof *wr);
        for (int i = 0; i < N; i++) {
            int p[2];
            if (pipe(p) < 0) { perror("pipe"); return 1; }
            rd[i] = p[0];
            wr[i] = p[1];
        }
        if (write(wr[N - 1], "x", 1) != 1) return 1;   // only the last pipe is readable

        struct pollfd *pf = malloc(N * sizeof *pf);
        for (int i = 0; i < N; i++) pf[i] = (struct pollfd){.fd = rd[i], .events = POLLIN};
        double t = now_us();
        for (int c = 0; c < CALLS; c++) poll(pf, N, 0);
        double poll_us = (now_us() - t) / CALLS;

        int ep = epoll_create1(0);
        t = now_us();
        for (int i = 0; i < N; i++) {
            struct epoll_event ev = {.events = EPOLLIN, .data.fd = rd[i]};
            epoll_ctl(ep, EPOLL_CTL_ADD, rd[i], &ev);
        }
        double add_us = now_us() - t;
        struct epoll_event out[16];
        t = now_us();
        for (int c = 0; c < CALLS; c++) epoll_wait(ep, out, 16, 0);
        double ep_us = (now_us() - t) / CALLS;

        printf("%6d  %14.2f  %18.2f  %16.0f\n", N, poll_us, ep_us, add_us);
        close(ep);
        for (int i = 0; i < N; i++) { close(rd[i]); close(wr[i]); }
        free(rd); free(wr); free(pf);
    }
    return 0;
}
```

---

## Scaling: the numbers

```sh
cat /proc/sys/fs/epoll/max_user_watches
gcc -O2 -Wall scale.c -o scale
./scale
```

```output
132763
     N    poll us/call  epoll_wait us/call  epoll_ctl ADD us
    10            1.23                0.79                17
   100            5.45                0.82               156
  1000           66.66                0.73              1618
 10000          613.04                0.65             14832
```

- Measured on a small VPS (2 vCPU Xeon E5-2680 v4); your numbers will differ, the trend should not.
- `poll` grows linearly with N; `epoll_wait` stays under a microsecond. Adding fds costs about 1.5 us each, once.

---

## Cheat sheet

- Multiplexing asks the kernel which fds are ready, and sleeps until one is.
- `select`: `fd_set` bitmap, rebuild every call, never fds >= `FD_SETSIZE` (1024).
- `poll`: `struct pollfd` array, any fd number, still O(N) per call.
- `epoll_create1(EPOLL_CLOEXEC)`, `epoll_ctl(ADD/MOD/DEL)` once per fd, `epoll_wait` returns only ready entries.
- `EPOLLERR` and `EPOLLHUP` are always reported; `read` returning 0 means EOF.
- Edge-triggered (`EPOLLET`): non-blocking fds, read/write until `EAGAIN`.
- `EPOLLONESHOT` for thread pools; `EPOLLEXCLUSIVE` (4.5+) for one fd in many instances.
- `EPOLL_CTL_DEL` before `close`; regular files are not supported (`EPERM`).

Next: **linux06_mmap**, `mmap` and shared memory.
