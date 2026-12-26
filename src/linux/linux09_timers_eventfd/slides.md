<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c   source file (the word after the language is its path relative to demo/)
  ```sh         commands to type
  ```output     what they printed (real, from demo/out.txt)
-->

---

## What you need

**gcc** and **strace** on Linux. These outputs are from a small VPS (2 vCPU Xeon E5-2680 v4, Ubuntu 24.04).

```sh
uname -r
gcc --version | head -1
```

```output
$ uname -r
6.8.0-31-generic

$ gcc --version | head -1
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

- Each `.c` file is a standalone program; `run.sh` runs every command below in order.
- `-Wno-unused-result` keeps the demos short. Real code checks what `read` and `write` return.

---

## timer.c: a timer you can read()

```c timer.c
// timer.c: a timer you can read(). First expiry after 50 ms,
// then every 100 ms.
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/timerfd.h>
#include <time.h>
#include <unistd.h>

static double t0;
static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}
static struct timespec ms(long m) {
    return (struct timespec){m / 1000, m % 1000 * 1000000};
}

int main(void) {
    int tfd = timerfd_create(CLOCK_MONOTONIC, TFD_CLOEXEC);
    struct itimerspec s = {.it_value = ms(50),       // first
                           .it_interval = ms(100)};  // then every
    timerfd_settime(tfd, 0, &s, NULL);
    t0 = now_ms();

    for (int i = 0; i < 4; i++) {
        if (i == 3) {
            puts("        ... busy for 350 ms ...");
            usleep(350000);
        }
        uint64_t n;                                  // always 8 bytes
        read(tfd, &n, sizeof n);                     // sleeps until expiry
        printf("%5.0f ms  read: %lu expiration(s)\n", now_ms() - t0, n);
    }

    s = (struct itimerspec){0};                      // all zero: disarm
    timerfd_settime(tfd, 0, &s, NULL);
    fcntl(tfd, F_SETFL, O_NONBLOCK);
    uint64_t n;
    ssize_t r = read(tfd, &n, sizeof n);
    printf("disarmed: read = %zd (%s)\n", r, strerror(errno));
    r = read(tfd, &n, 4);
    printf("4-byte buffer: read = %zd (%s)\n", r, strerror(errno));
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result timer.c -o timer
./timer
```

```output
$ gcc -O2 -Wall -Wno-unused-result timer.c -o timer

$ ./timer
   52 ms  read: 1 expiration(s)
  150 ms  read: 1 expiration(s)
  250 ms  read: 1 expiration(s)
        ... busy for 350 ms ...
  600 ms  read: 3 expiration(s)
disarmed: read = -1 (Resource temporarily unavailable)
4-byte buffer: read = -1 (Invalid argument)
```

- `it_value` is the first expiry, `it_interval` the period. `it_value` = 0 **disarms** the timer.
- `read` returns 8 bytes: the number of expirations since the last read. After 350 ms of being busy it is 3.
- Disarmed and non-blocking: `EAGAIN`. A buffer smaller than 8 bytes: `EINVAL`.

---

## drift.c: sleeping in a loop drifts

```c drift.c
// drift.c: do 5 ms of work every 50 ms, 20 times. Once with
// nanosleep after the work, once with a periodic timerfd.
#include <stdint.h>
#include <stdio.h>
#include <sys/timerfd.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}
static void work(void) {
    double end = now_ms() + 5;
    while (now_ms() < end) {}
}

int main(void) {
    struct timespec p = {0, 50 * 1000000};
    double t0 = now_ms();
    for (int i = 0; i < 20; i++) {
        nanosleep(&p, NULL);
        work();
    }
    double a = now_ms() - t0;

    int tfd = timerfd_create(CLOCK_MONOTONIC, 0);
    struct itimerspec s = {p, p};
    timerfd_settime(tfd, 0, &s, NULL);
    t0 = now_ms();
    for (int i = 0; i < 20; i++) {
        uint64_t n;
        read(tfd, &n, sizeof n);
        work();
    }
    double b = now_ms() - t0;
    printf("20 periods of 50 ms, 5 ms of work in each\n");
    printf("nanosleep loop: %6.1f ms\n", a);
    printf("timerfd loop:   %6.1f ms\n", b);
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result drift.c -o drift
./drift
```

```output
$ gcc -O2 -Wall -Wno-unused-result drift.c -o drift

$ ./drift
20 periods of 50 ms, 5 ms of work in each
nanosleep loop: 1117.8 ms
timerfd loop:   1005.2 ms
```

- Measured on a small VPS. The `nanosleep` loop adds the work and the wakeup delay to every period.
- The periodic timerfd stays on its grid: 20 periods of 50 ms, plus the work of the last one.

---

## event.c: a counter behind an fd

```c event.c
// event.c: a 64-bit counter in the kernel, behind an fd.
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/eventfd.h>
#include <unistd.h>

static void add(int fd, uint64_t v) {
    ssize_t r = write(fd, &v, sizeof v);
    printf("  write %lu -> %s\n", v, r < 0 ? strerror(errno) : "ok");
}
static void take(int fd) {
    uint64_t v;
    if (read(fd, &v, sizeof v) < 0)
        printf("  read -> %s\n", strerror(errno));
    else
        printf("  read -> %lu\n", v);
}

int main(void) {
    puts("counter mode:");
    int e = eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC);
    add(e, 1);
    add(e, 1);
    add(e, 5);
    take(e);                    // the sum, and back to zero
    take(e);

    puts("semaphore mode:");
    int s = eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC | EFD_SEMAPHORE);
    add(s, 3);
    for (int i = 0; i < 4; i++)
        take(s);                // one at a time

    puts("overflow:");
    add(e, UINT64_MAX - 1);     // the largest value it can hold
    add(e, 1);
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result event.c -o event
./event
```

```output
$ gcc -O2 -Wall -Wno-unused-result event.c -o event

$ ./event
counter mode:
  write 1 -> ok
  write 1 -> ok
  write 5 -> ok
  read -> 7
  read -> Resource temporarily unavailable
semaphore mode:
  write 3 -> ok
  read -> 1
  read -> 1
  read -> 1
  read -> Resource temporarily unavailable
overflow:
  write 18446744073709551614 -> ok
  write 1 -> Resource temporarily unavailable
```

- Counter mode: writes add up, one `read` returns the sum and resets it to zero.
- `EFD_SEMAPHORE`: every `read` returns 1 and takes 1 away.
- The largest value is 2^64 - 2. A write that would pass it blocks, or fails with `EAGAIN`.

---

## sig.c: signals as data

```c sig.c
// sig.c: signals as data. "./sig" blocks them first, as it should.
// "./sig noblock" forgets to.
#include <signal.h>
#include <stdio.h>
#include <sys/signalfd.h>
#include <unistd.h>

int main(int argc, char **argv) {
    (void)argv;
    setvbuf(stdout, NULL, _IOLBF, 0);
    sigset_t m;
    sigemptyset(&m);
    sigaddset(&m, SIGTERM);
    sigaddset(&m, SIGUSR1);
    sigaddset(&m, SIGRTMIN);
    if (argc == 1)
        sigprocmask(SIG_BLOCK, &m, NULL);   // no default action
    int sfd = signalfd(-1, &m, SFD_NONBLOCK | SFD_CLOEXEC);

    puts("raising SIGUSR1 x3, SIGRTMIN x3, SIGTERM x1");
    for (int i = 0; i < 3; i++) {
        kill(getpid(), SIGUSR1);
        kill(getpid(), SIGRTMIN);
    }
    kill(getpid(), SIGTERM);

    struct signalfd_siginfo si[8];          // read many at once
    ssize_t n = read(sfd, si, sizeof si);
    printf("one read: %zd bytes = %zd signals\n", n, n / (ssize_t)sizeof si[0]);
    for (int i = 0; i < n / (ssize_t)sizeof si[0]; i++)
        printf("  signal %2u from pid %s, uid %u\n", si[i].ssi_signo,
               si[i].ssi_pid == (unsigned)getpid() ? "self" : "other",
               si[i].ssi_uid);
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result sig.c -o sig
./sig
./sig noblock; echo exit status $?
```

```output
$ gcc -O2 -Wall -Wno-unused-result sig.c -o sig

$ ./sig
raising SIGUSR1 x3, SIGRTMIN x3, SIGTERM x1
one read: 640 bytes = 5 signals
  signal 10 from pid self, uid 1000
  signal 15 from pid self, uid 1000
  signal 34 from pid self, uid 1000
  signal 34 from pid self, uid 1000
  signal 34 from pid self, uid 1000

$ ./sig noblock; echo exit status $?
raising SIGUSR1 x3, SIGRTMIN x3, SIGTERM x1
User defined signal 1
exit status 138
```

- Seven signals were sent, five were read: standard signals (10, 15) do not queue, real-time signals (34) do.
- Without `sigprocmask` the default action still runs: the first `SIGUSR1` kills the process (128 + 10 = 138).

---

## loop.c: all three in one epoll loop

A tick from a timerfd, results from a worker thread through an eventfd, and signals from a signalfd.

```c loop.c
// loop.c: one epoll loop, three kinds of events. A periodic tick
// (timerfd), results from a worker thread (eventfd), and SIGHUP,
// SIGINT, SIGTERM (signalfd).
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/epoll.h>
#include <sys/eventfd.h>
#include <sys/signalfd.h>
#include <sys/timerfd.h>
#include <time.h>
#include <unistd.h>

static int efd;                              // worker -> loop
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static int queue[64], queued;                // guarded by mu

static double now_ms(void) {
    static double t0;
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    double m = t.tv_sec * 1e3 + t.tv_nsec / 1e6;
    if (t0 == 0)
        t0 = m;
    return m - t0;
}

static void post(int result) {
    pthread_mutex_lock(&mu);
    queue[queued++ % 64] = result;           // 1. the data
    pthread_mutex_unlock(&mu);
    uint64_t one = 1;
    write(efd, &one, sizeof one);            // 2. the wakeup
}

static void *worker(void *arg) {
    (void)arg;
    usleep(130000);
    post(1);                                 // a single result
    usleep(200000);
    post(2);                                 // three in a burst
    post(3);
    post(4);
    return NULL;
}

static void tick_every(int tfd, long ms) {
    struct timespec p = {ms / 1000, ms % 1000 * 1000000};
    struct itimerspec s = {.it_interval = p, .it_value = p};
    timerfd_settime(tfd, 0, &s, NULL);
}

static void watch(int ep, int fd) {
    struct epoll_event ev = {.events = EPOLLIN, .data.fd = fd};
    epoll_ctl(ep, EPOLL_CTL_ADD, fd, &ev);
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    now_ms();
    sigset_t m;
    sigemptyset(&m);
    sigaddset(&m, SIGHUP);
    sigaddset(&m, SIGINT);
    sigaddset(&m, SIGTERM);
    pthread_sigmask(SIG_BLOCK, &m, NULL);    // before any thread

    int sfd = signalfd(-1, &m, SFD_NONBLOCK | SFD_CLOEXEC);
    int tfd = timerfd_create(CLOCK_MONOTONIC, TFD_NONBLOCK | TFD_CLOEXEC);
    efd = eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC);
    int ep = epoll_create1(EPOLL_CLOEXEC);
    watch(ep, sfd);
    watch(ep, tfd);
    watch(ep, efd);
    tick_every(tfd, 100);

    pthread_t th;
    pthread_create(&th, NULL, worker, NULL);

    int running = 1, waits = 0;
    while (running) {
        struct epoll_event ev[8];
        int n = epoll_wait(ep, ev, 8, -1);   // the only place we sleep
        waits++;
        for (int i = 0; i < n; i++) {
            int fd = ev[i].data.fd;
            uint64_t v;
            if (fd == tfd && read(tfd, &v, sizeof v) == sizeof v) {
                printf("%5.0f ms  timer   %lu tick(s)\n", now_ms(), v);
            } else if (fd == efd && read(efd, &v, sizeof v) == sizeof v) {
                pthread_mutex_lock(&mu);
                printf("%5.0f ms  event   counter %lu, %d result(s)\n",
                       now_ms(), v, queued);
                queued = 0;
                pthread_mutex_unlock(&mu);
            } else if (fd == sfd) {
                struct signalfd_siginfo si;
                while (read(sfd, &si, sizeof si) == sizeof si) {
                    printf("%5.0f ms  signal  %u\n", now_ms(), si.ssi_signo);
                    if (si.ssi_signo == SIGHUP)
                        tick_every(tfd, 250);   // "reload": slower tick
                    else
                        running = 0;            // leave the loop
                }
            }
        }
    }
    pthread_join(th, NULL);
    printf("clean exit after %d epoll_wait calls\n", waits);
    close(ep); close(efd); close(tfd); close(sfd);
    return 0;
}
```

- Block the signals **before** creating threads: new threads inherit the mask.
- `post()`: first the data in the queue, then the wakeup. The loop does it in the same order: `read`, then empty the queue.
- `SIGHUP` re-arms the timer with 250 ms; `SIGINT` and `SIGTERM` leave the loop.

---

## Run the loop

```sh
gcc -O2 -Wall -Wno-unused-result -pthread loop.c -o loop
./loop & sleep 0.55; kill -HUP $!; sleep 0.8; kill -TERM $!; wait
```

```output
$ gcc -O2 -Wall -Wno-unused-result -pthread loop.c -o loop

$ ./loop & sleep 0.55; kill -HUP $!; sleep 0.8; kill -TERM $!; wait
  100 ms  timer   1 tick(s)
  131 ms  event   counter 1, 1 result(s)
  200 ms  timer   1 tick(s)
  300 ms  timer   1 tick(s)
  331 ms  event   counter 3, 3 result(s)
  400 ms  timer   1 tick(s)
  500 ms  timer   1 tick(s)
  552 ms  signal  1
  803 ms  timer   1 tick(s)
 1052 ms  timer   1 tick(s)
 1302 ms  timer   1 tick(s)
 1354 ms  signal  15
clean exit after 12 epoll_wait calls
```

- At 331 ms three results arrive with a single wakeup: counter 3.
- After signal 1 (`SIGHUP`) the ticks come every 250 ms.
- Signal 15 (`SIGTERM`) ends the loop in normal code: a clean exit after 12 `epoll_wait` calls.

---

## strace: what the loop asks the kernel

```sh
strace -f -o st.txt timeout -s TERM 0.25 ./loop
grep -oE '(signalfd4|timerfd_|eventfd2|epoll_ctl|epoll_wait).*' st.txt | head -14
```

```output
$ strace -f -o st.txt timeout -s TERM 0.25 ./loop
  101 ms  timer   1 tick(s)
  133 ms  event   counter 1, 1 result(s)
  202 ms  timer   1 tick(s)
  246 ms  signal  15
clean exit after 4 epoll_wait calls

$ grep -oE '(signalfd4|timerfd_|eventfd2|epoll_ctl|epoll_wait).*' st.txt | head -14
signalfd4(-1, [HUP INT TERM], 8, SFD_CLOEXEC|SFD_NONBLOCK) = 3
timerfd_create(CLOCK_MONOTONIC, TFD_CLOEXEC|TFD_NONBLOCK) = 4
eventfd2(0, EFD_CLOEXEC|EFD_NONBLOCK) = 5
epoll_ctl(6, EPOLL_CTL_ADD, 3, {events=EPOLLIN, data={u32=3, u64=3}}) = 0
epoll_ctl(6, EPOLL_CTL_ADD, 4, {events=EPOLLIN, data={u32=4, u64=4}}) = 0
epoll_ctl(6, EPOLL_CTL_ADD, 5, {events=EPOLLIN, data={u32=5, u64=5}}) = 0
timerfd_settime(4, 0, {it_interval={tv_sec=0, tv_nsec=100000000}, it_value={tv_sec=0, tv_nsec=100000000}}, NULL) = 0
epoll_wait(6,  <unfinished ...>
epoll_wait resumed>[{events=EPOLLIN, data={u32=4, u64=4}}], 8, -1) = 1
epoll_wait(6,  <unfinished ...>
epoll_wait resumed>[{events=EPOLLIN, data={u32=5, u64=5}}], 8, -1) = 1
epoll_wait(6,  <unfinished ...>
epoll_wait resumed>[{events=EPOLLIN, data={u32=4, u64=4}}], 8, -1) = 1
epoll_wait(6,  <unfinished ...>
```

- Three calls create the fds, three `epoll_ctl` calls register them, then only `epoll_wait` (and the reads, not shown by this `grep`).
- `unfinished` / `resumed`: the call was sleeping while strace followed another thread.

---

## spin.c: the fd nobody reads

```c spin.c
// spin.c: what if the loop never read()s the timerfd? Count how
// often epoll_wait returns in the 100 ms after a single expiry.
#include <stdint.h>
#include <stdio.h>
#include <sys/epoll.h>
#include <sys/timerfd.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static void run(const char *name, uint32_t events, int do_read) {
    int tfd = timerfd_create(CLOCK_MONOTONIC, TFD_NONBLOCK);
    struct itimerspec s = {.it_value.tv_nsec = 10 * 1000000};  // once
    timerfd_settime(tfd, 0, &s, NULL);
    int ep = epoll_create1(0);
    struct epoll_event ev = {.events = events};
    epoll_ctl(ep, EPOLL_CTL_ADD, tfd, &ev);

    long wakeups = 0;
    double end = now_ms() + 110;
    while (now_ms() < end) {
        if (epoll_wait(ep, &ev, 1, 20) == 1) {
            wakeups++;
            uint64_t n;
            if (do_read)
                read(tfd, &n, sizeof n);
        }
    }
    printf("%-28s %6ld wakeup(s)\n", name, wakeups);
    close(ep);
    close(tfd);
}

int main(void) {
    run("level, with read", EPOLLIN, 1);
    run("level, read forgotten", EPOLLIN, 0);
    run("edge, read forgotten", EPOLLIN | EPOLLET, 0);
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result spin.c -o spin
./spin
```

```output
$ gcc -O2 -Wall -Wno-unused-result spin.c -o spin

$ ./spin
level, with read                  1 wakeup(s)
level, read forgotten         95028 wakeup(s)
edge, read forgotten              1 wakeup(s)
```

- Level-triggered epoll reports the fd until it is read: about 95,000 wakeups in 100 ms on a small VPS.
- Edge-triggered mode hides the mistake. The fix is to always `read` the fd.

---

## inherit.c: the mask survives exec

```c inherit.c
// inherit.c: a blocked signal stays blocked across fork and exec.
// Start "sleep 1", send it SIGTERM after 100 ms, see when it dies.
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static void run(const char *name, int reset) {
    double t0 = now_ms();
    pid_t pid = fork();
    if (pid == 0) {
        if (reset) {                        // the fix
            sigset_t none;
            sigemptyset(&none);
            sigprocmask(SIG_SETMASK, &none, NULL);
        }
        execlp("sleep", "sleep", "1", (char *)NULL);
        _exit(127);
    }
    usleep(100000);
    kill(pid, SIGTERM);
    int st;
    waitpid(pid, &st, 0);
    printf("%-16s child gone after %4.0f ms: ", name, now_ms() - t0);
    if (WIFSIGNALED(st))
        printf("killed by %s\n", strsignal(WTERMSIG(st)));
    else
        printf("exit status %d\n", WEXITSTATUS(st));
}

int main(void) {
    sigset_t m;
    sigemptyset(&m);
    sigaddset(&m, SIGTERM);
    sigprocmask(SIG_BLOCK, &m, NULL);       // as for signalfd
    run("mask inherited:", 0);
    run("mask reset:", 1);
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result inherit.c -o inherit
./inherit
```

```output
$ gcc -O2 -Wall -Wno-unused-result inherit.c -o inherit

$ ./inherit
mask inherited:  child gone after 1002 ms: exit status 0
mask reset:      child gone after  101 ms: killed by Terminated
```

- The child inherits the blocked `SIGTERM` and ignores it until it ends by itself.
- Reset the mask between `fork` and `exec`, and the child dies at once.

---

## look.c: the fds in /proc

```c look.c
// look.c: the three fds as /proc shows them.
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/eventfd.h>
#include <sys/signalfd.h>
#include <sys/timerfd.h>
#include <unistd.h>

static void show(int fd) {
    char path[64], buf[256];
    snprintf(path, sizeof path, "/proc/self/fd/%d", fd);
    ssize_t n = readlink(path, buf, sizeof buf - 1);
    buf[n > 0 ? n : 0] = 0;
    printf("fd %d -> %s\n", fd, buf);
    snprintf(path, sizeof path, "/proc/self/fdinfo/%d", fd);
    FILE *f = fopen(path, "r");
    while (f && fgets(buf, sizeof buf, f))
        if (!strstr(buf, "pos:") && !strstr(buf, "flags:")
            && !strstr(buf, "mnt_id:") && !strstr(buf, "ino:"))
            printf("     %s", buf);
    if (f)
        fclose(f);
}

int main(void) {
    int t = timerfd_create(CLOCK_MONOTONIC, 0);
    struct itimerspec s = {.it_interval.tv_nsec = 100000000,
                           .it_value.tv_nsec = 100000000};
    timerfd_settime(t, 0, &s, NULL);
    usleep(250000);                 // two periods pass, unread
    int e = eventfd(7, 0);
    sigset_t m;
    sigemptyset(&m);
    sigaddset(&m, SIGTERM);         // 15 -> bit 14 -> 0x4000
    int g = signalfd(-1, &m, 0);
    show(t);
    show(e);
    show(g);
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result look.c -o look
./look
```

```output
$ gcc -O2 -Wall -Wno-unused-result look.c -o look

$ ./look
fd 3 -> anon_inode:[timerfd]
     clockid: 1
     ticks: 1
     it_value: (0, 0)
     it_interval: (0, 100000000)
fd 4 -> anon_inode:[eventfd]
     eventfd-count:                7
     eventfd-id: 22
     eventfd-semaphore: 0
fd 5 -> anon_inode:[signalfd]
     sigmask:	0000000000004000
```

- `anon_inode`: there is no file behind these fds.
- `sigmask` 0x4000 is bit 14: signal 15, `SIGTERM`.
- `ticks: 1` after 250 ms with a 100 ms period: the kernel (fs/timerfd.c, v6.8) re-arms a periodic timer only when it is read, and computes the missed periods then.

---

## bench.c: eventfd vs pipe

```c bench.c
// bench.c: the cost of a wakeup, eventfd vs pipe.
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/eventfd.h>
#include <time.h>
#include <unistd.h>

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

struct chan { int r, w; };                 // read end, write end
struct pair { struct chan a, b; int n; };

static void sig(int fd) { uint64_t v = 1; write(fd, &v, sizeof v); }
static void wait1(int fd) { uint64_t v; read(fd, &v, sizeof v); }

static void *echo(void *p) {
    struct pair *x = p;
    for (int i = 0; i < x->n; i++) {
        wait1(x->a.r);
        sig(x->b.w);
    }
    return NULL;
}

static void run(const char *name, struct chan a, struct chan b) {
    enum { N = 1000000, M = 50000 };
    double t0 = now_ns();
    for (int i = 0; i < N; i++) {          // no sleeping involved
        sig(a.w);
        wait1(a.r);
    }
    double t1 = now_ns();
    struct pair x = {a, b, M};
    pthread_t th;
    pthread_create(&th, NULL, echo, &x);
    double t2 = now_ns();
    for (int i = 0; i < M; i++) {          // wake a thread, and back
        sig(a.w);
        wait1(b.r);
    }
    double t3 = now_ns();
    pthread_join(th, NULL);
    printf("%-8s write+read %5.0f ns   thread round trip %5.1f us\n",
           name, (t1 - t0) / N, (t3 - t2) / M / 1000);
}

int main(void) {
    int e1 = eventfd(0, 0), e2 = eventfd(0, 0), p1[2], p2[2];
    if (pipe(p1) || pipe(p2))
        return 1;
    run("eventfd", (struct chan){e1, e1}, (struct chan){e2, e2});
    run("pipe", (struct chan){p1[0], p1[1]}, (struct chan){p2[0], p2[1]});
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result -pthread bench.c -o bench
./bench
./bench
```

```output
$ gcc -O2 -Wall -Wno-unused-result -pthread bench.c -o bench

$ ./bench
eventfd  write+read  1391 ns   thread round trip  68.9 us
pipe     write+read  1623 ns   thread round trip  54.4 us

$ ./bench
eventfd  write+read  1383 ns   thread round trip  49.2 us
pipe     write+read  1638 ns   thread round trip  52.2 us
```

- Measured on a small VPS; numbers vary between runs.
- Without a thread switch the eventfd is a little cheaper. With one, the switch dominates and neither wins clearly.
- The better reason to use it: one fd instead of two, and no buffer to fill up.

---

## Cheat sheet

- `timerfd_create(CLOCK_MONOTONIC, TFD_NONBLOCK | TFD_CLOEXEC)`, then `timerfd_settime`.
- Absolute times: `TFD_TIMER_ABSTIME`. Clock jumps: `TFD_TIMER_CANCEL_ON_SET` and `ECANCELED`.
- `eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC)`: `write` adds, `read` returns and resets.
- Queue first, eventfd second.
- signalfd: block the signals first, before any thread. One `read` can return several signals.
- Standard signals merge: treat one as "at least once".
- Always read the fd, or level-triggered epoll spins.
- Reset the signal mask before `exec`.

Next: **linux10_inotify_locking**, inotify and file locking.
