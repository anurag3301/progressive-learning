<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux machine with at least **2 CPUs** and **gcc** (these outputs: gcc 13.3, Ubuntu 24.04, kernel 6.8, on a small VPS with 2 vCPUs). No root needed.

```sh
uname -r
nproc
cat /proc/sys/kernel/sched_autogroup_enabled
cat /proc/self/autogroup
```

```output
6.8.0-31-generic
2
1
/autogroup-31432 nice 0
```

- the video's job ran at **nice 10**, and every demo works relative to the nice value it inherits; to get the same numbers, start your shell with `nice -n 10 bash`
- autogroup is on: nice only competes against processes of the same session (kernels built without autogroup, such as WSL2's, have no such files)
- timings on a VPS are noisy; shares and counts are what to compare

---

## A thread as the scheduler sees it

```sh
sh -c 'cat /proc/$$/sched' | grep -E '^sh|vruntime|sum_exec|nr_.*switches|load.weight|^policy|^prio'
```

```output
sh (258914, #threads: 1)
se.vruntime                                  :      75685598.001070
se.sum_exec_runtime                          :             0.940292
nr_switches                                  :                    2
nr_voluntary_switches                        :                    2
nr_involuntary_switches                      :                    0
se.load.weight                               :               112640
policy                                       :                    0
prio                                         :                  130
```

- Linux schedules **threads** (tasks); this is one `sh`
- `vruntime`: its virtual runtime; `sum_exec_runtime`: CPU time used, in ms
- `policy 0` = `SCHED_OTHER`; `prio 130` = 120 + nice **10**
- `load.weight 112640` = 110 x 1024: the nice 10 weight in the kernel's fixed-point format

---

## What chrt and taskset do, as syscalls

```c policy.c
// policy.c: what chrt and taskset do, as raw syscalls. Prints our policy, nice,
// affinity and CPU; then tries a real-time policy without privileges.
#define _GNU_SOURCE
#include <errno.h>
#include <sched.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>
#include <unistd.h>

static const char *name(int p) {
    switch (p) {
    case SCHED_OTHER: return "SCHED_OTHER";
    case SCHED_FIFO: return "SCHED_FIFO";
    case SCHED_RR: return "SCHED_RR";
    case SCHED_BATCH: return "SCHED_BATCH";
    case SCHED_IDLE: return "SCHED_IDLE";
    }
    return "?";
}

static void show(const char *when) {
    cpu_set_t s;
    sched_getaffinity(0, sizeof s, &s);
    printf("%-21s %-11s nice %2d  CPUs", when,
           name(sched_getscheduler(0)), getpriority(PRIO_PROCESS, 0));
    for (int c = 0; c < CPU_SETSIZE; c++)
        if (CPU_ISSET(c, &s)) printf(" %d", c);
    printf("  on CPU %d\n", sched_getcpu());
}

int main(void) {
    show("at start:");

    cpu_set_t s;                                   // taskset -c 1
    CPU_ZERO(&s);
    CPU_SET(1, &s);
    sched_setaffinity(0, sizeof s, &s);
    show("after setaffinity(1):");

    struct rlimit rl;
    getrlimit(RLIMIT_RTPRIO, &rl);
    printf("RLIMIT_RTPRIO = %ld\n", (long)rl.rlim_cur);
    struct sched_param p = {.sched_priority = 10}; // chrt -f 10
    if (sched_setscheduler(0, SCHED_FIFO, &p) != 0)
        printf("sched_setscheduler(SCHED_FIFO, 10): %s\n", strerror(errno));

    p.sched_priority = 0;                           // chrt -b 0
    if (sched_setscheduler(0, SCHED_BATCH, &p) == 0) show("after SCHED_BATCH:");
    if (sched_setscheduler(0, SCHED_IDLE, &p) == 0) show("after SCHED_IDLE:");
    if (sched_setscheduler(0, SCHED_OTHER, &p) != 0)
        printf("back to SCHED_OTHER: %s\n", strerror(errno));
    errno = 0;
    if (setpriority(PRIO_PROCESS, 0, getpriority(PRIO_PROCESS, 0) - 1) != 0)
        printf("lower our nice by 1: %s\n", strerror(errno));
    return 0;
}
```

---

## Down is allowed, up is not

```sh
gcc -O2 -Wall policy.c -o policy && ./policy
```

```output
at start:             SCHED_OTHER nice 10  CPUs 0 1  on CPU 1
after setaffinity(1): SCHED_OTHER nice 10  CPUs 1  on CPU 1
RLIMIT_RTPRIO = 0
sched_setscheduler(SCHED_FIFO, 10): Operation not permitted
after SCHED_BATCH:    SCHED_BATCH nice 10  CPUs 1  on CPU 1
after SCHED_IDLE:     SCHED_IDLE  nice 10  CPUs 1  on CPU 1
back to SCHED_OTHER: Operation not permitted
lower our nice by 1: Permission denied
```

- `sched_setaffinity` (what `taskset` uses) restricts the thread to CPU 1
- real-time `SCHED_FIFO` fails: `RLIMIT_RTPRIO` is 0 for this user
- `SCHED_BATCH` and `SCHED_IDLE` work; going back to `SCHED_OTHER` or lowering nice needs root, `CAP_SYS_NICE` or a nonzero `RLIMIT_RTPRIO`

---

## Measuring CPU share by nice level

```c share.c
// share.c: CPU-bound children pinned to ONE CPU, each with its own nice offset
// (or SCHED_IDLE / SCHED_BATCH). Run for a few seconds, then report how much CPU
// each got, next to the share predicted by the kernel's nice-to-weight table.
// usage: ./share SECONDS spec...   spec = +N (nice offset), idle, batch
#define _GNU_SOURCE
#include <sched.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

// kernel/sched/core.c: sched_prio_to_weight[40], index = nice + 20
static const int weight[40] = {
    88761, 71755, 56483, 46273, 36291, 29154, 23254, 18705, 14949, 11916,
     9548,  7620,  6100,  4904,  3906,  3121,  2501,  1991,  1586,  1277,
     1024,   820,   655,   526,   423,   335,   272,   215,   172,   137,
      110,    87,    70,    56,    45,    36,    29,    23,    18,    15,
};

static long proc_field(pid_t pid, const char *key) {
    char path[64], line[256];
    snprintf(path, sizeof path, "/proc/%d/sched", pid);
    FILE *f = fopen(path, "r");
    long v = -1;
    while (f && fgets(line, sizeof line, f))
        if (strncmp(line, key, strlen(key)) == 0) {
            char *c = strchr(line, ':');
            v = c ? (long)atof(c + 1) : -1;
        }
    if (f) fclose(f);
    return v;
}

int main(int argc, char **argv) {
    int secs = atoi(argv[1]), n = argc - 2;
    volatile unsigned long *work = mmap(0, 4096, PROT_READ | PROT_WRITE,
                                        MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    volatile int *go = (volatile int *)(work + 64);
    pid_t pid[16];
    int nice_of[16], w[16];
    int base = getpriority(PRIO_PROCESS, 0);

    for (int i = 0; i < n; i++) {
        const char *s = argv[i + 2];
        nice_of[i] = base;
        if (s[0] == '+') nice_of[i] = base + atoi(s + 1);
        if (nice_of[i] > 19) nice_of[i] = 19;
        w[i] = strcmp(s, "idle") == 0 ? 3 : weight[nice_of[i] + 20];   // WEIGHT_IDLEPRIO = 3
        pid[i] = fork();
        if (pid[i] == 0) {
            cpu_set_t set;
            CPU_ZERO(&set);
            CPU_SET(0, &set);                       // everyone on CPU 0
            sched_setaffinity(0, sizeof set, &set);
            struct sched_param p = {0};
            if (strcmp(s, "idle") == 0) sched_setscheduler(0, SCHED_IDLE, &p);
            else if (strcmp(s, "batch") == 0) sched_setscheduler(0, SCHED_BATCH, &p);
            else setpriority(PRIO_PROCESS, 0, nice_of[i]);
            while (!*go) ;                          // start together
            for (;;) work[i * 8]++;                 // burn CPU, count progress
        }
    }
    usleep(200000);
    *go = 1;
    sleep(secs);
    long rt[16], inv[16];
    double total = 0, wsum = 0;
    for (int i = 0; i < n; i++) {
        rt[i] = proc_field(pid[i], "se.sum_exec_runtime");   // ms
        inv[i] = proc_field(pid[i], "nr_involuntary_switches");
        total += rt[i];
        wsum += w[i];
    }
    for (int i = 0; i < n; i++) kill(pid[i], SIGKILL);
    for (int i = 0; i < n; i++) waitpid(pid[i], 0, 0);
    for (int i = 0; i < n; i++) {
        const char *s = argv[i + 2];
        char label[32];
        if (strcmp(s, "idle") == 0) snprintf(label, sizeof label, "SCHED_IDLE");
        else if (strcmp(s, "batch") == 0) snprintf(label, sizeof label, "SCHED_BATCH n%d", nice_of[i]);
        else snprintf(label, sizeof label, "nice %d", nice_of[i]);
        printf("%-14s w %3d  cpu %4ld ms  %4.1f%% (predicted %4.1f%%)  preempted %3ld\n",
               label, w[i], rt[i], 100.0 * rt[i] / total, 100.0 * w[i] / wsum, inv[i]);
    }
    return 0;
}
```

---

## Two tasks: share follows the weights

All children are pinned to CPU 0; each run lasts 3 seconds.

```sh
gcc -O2 -Wall share.c -o share
./share 3 +0 +0
./share 3 +0 +1
./share 3 +0 +5
```

```output
nice 10        w 110  cpu 1600 ms  50.0% (predicted 50.0%)  preempted 796
nice 10        w 110  cpu 1600 ms  50.0% (predicted 50.0%)  preempted 797
nice 10        w 110  cpu 1785 ms  55.8% (predicted 55.8%)  preempted 695
nice 11        w  87  cpu 1412 ms  44.2% (predicted 44.2%)  preempted 694
nice 10        w 110  cpu 2412 ms  75.3% (predicted 75.3%)  preempted 408
nice 15        w  36  cpu  791 ms  24.7% (predicted 24.7%)  preempted 396
```

- equal nice: 50/50, as predicted
- one nice step (weights 110 vs 87): 55.8 / 44.2, a real difference of about 12% of the CPU
- five steps (110 vs 36): 75.3 / 24.7, exactly the weight ratio
- both tasks are preempted about equally often; the heavy one simply gets longer slices

---

## Three tasks, and SCHED_IDLE

```sh
./share 3 +0 +0 +5
./share 3 +0 idle
```

```output
nice 10        w 110  cpu 1373 ms  42.9% (predicted 43.0%)  preempted 687
nice 10        w 110  cpu 1374 ms  43.0% (predicted 43.0%)  preempted 689
nice 15        w  36  cpu  451 ms  14.1% (predicted 14.1%)  preempted 226
nice 10        w 110  cpu 3113 ms  97.3% (predicted 97.3%)  preempted  65
SCHED_IDLE     w   3  cpu   86 ms   2.7% (predicted  2.7%)  preempted  45
```

- share = own weight / sum of the weights on that CPU: 43 / 43 / 14
- `SCHED_IDLE` has a fixed weight of 3 (nice 19 is 15) and still got 2.7%: it means a tiny weight, not "only when idle"
- these are shares of **one contended CPU**; with a free CPU, a niced task runs at full speed

---

## Context switch cost: pipe ping-pong

```c pingpong.c
// pingpong.c: two processes bounce one byte through two pipes. Each round trip
// needs the other process to wake up, so it measures wakeup + context switch.
// usage: ./pingpong same|split   (same = both on CPU 0, split = CPU 0 and CPU 1)
#define _GNU_SOURCE
#include <sched.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void pin(int cpu) {
    cpu_set_t s;
    CPU_ZERO(&s);
    CPU_SET(cpu, &s);
    sched_setaffinity(0, sizeof s, &s);
}

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

int main(int argc, char **argv) {
    int same = argc > 1 && strcmp(argv[1], "same") == 0;
    enum { N = 200000 };
    int ab[2], ba[2];
    char c = 'x';
    if (pipe(ab) || pipe(ba)) return 1;
    if (fork() == 0) {
        pin(same ? 0 : 1);
        for (int i = 0; i < N; i++) {
            if (read(ab[0], &c, 1) != 1 || write(ba[1], &c, 1) != 1) _exit(1);
        }
        _exit(0);
    }
    pin(0);
    double t0 = now();
    for (int i = 0; i < N; i++) {
        if (write(ab[1], &c, 1) != 1 || read(ba[0], &c, 1) != 1) return 1;
    }
    double t1 = now();
    wait(0);
    struct rusage me, kid;
    getrusage(RUSAGE_SELF, &me);
    getrusage(RUSAGE_CHILDREN, &kid);
    printf("%s: %d round trips in %.3f s = %.2f us per round trip\n",
           same ? "same CPU " : "two CPUs ", N, t1 - t0, (t1 - t0) / N * 1e6);
    printf("           voluntary context switches: parent %ld, child %ld\n",
           me.ru_nvcsw, kid.ru_nvcsw);
    return 0;
}
```

```sh
gcc -O2 -Wall pingpong.c -o pingpong
./pingpong same
./pingpong split
```

```output
same CPU : 200000 round trips in 1.931 s = 9.65 us per round trip
           voluntary context switches: parent 162441, child 162164
two CPUs : 200000 round trips in 9.395 s = 46.97 us per round trip
           voluntary context switches: parent 199563, child 199510
```

- one CPU: about 10 us per round trip (four syscalls, two switches), so a few us per switch on this VPS
- two CPUs: almost **5x slower**: the waker has to wake another, often idle, CPU (on a VM possibly via the hypervisor; not traced)
- nearly every `read` blocked: up to one voluntary switch per round trip per process

---

## Wakeup latency of a sleeper

```c wakeup.c
// wakeup.c: a thread that sleeps 1 ms, 2000 times, and measures how late it
// wakes up. Optionally start CPU hogs first (on every CPU), at a nice offset.
// usage: ./wakeup HOGS [+NICE] [slack]   (slack: timer slack 1 ns instead of 50 us)
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static long ns(struct timespec t) { return t.tv_sec * 1000000000L + t.tv_nsec; }

static int cmp(const void *a, const void *b) {
    long x = *(const long *)a, y = *(const long *)b;
    return (x > y) - (x < y);
}

int main(int argc, char **argv) {
    int hogs = atoi(argv[1]);
    int off = argc > 2 && argv[2][0] == '+' ? atoi(argv[2] + 1) : 0;
    int tight = argc > 1 && strcmp(argv[argc - 1], "slack") == 0;
    if (tight) prctl(PR_SET_TIMERSLACK, 1);
    printf("slack %5d ns  ", prctl(PR_GET_TIMERSLACK));
    pid_t pid[16];
    for (int i = 0; i < hogs; i++)
        if ((pid[i] = fork()) == 0) {
            setpriority(PRIO_PROCESS, 0, getpriority(PRIO_PROCESS, 0) + off);
            for (volatile unsigned long x = 0;; x++) ;
        }
    usleep(300000);
    enum { N = 2000 };
    static long late[N];
    for (int i = 0; i < N; i++) {
        struct timespec a, b, d = {0, 1000000};
        clock_gettime(CLOCK_MONOTONIC, &a);
        clock_nanosleep(CLOCK_MONOTONIC, 0, &d, 0);
        clock_gettime(CLOCK_MONOTONIC, &b);
        late[i] = ns(b) - ns(a) - 1000000;
    }
    for (int i = 0; i < hogs; i++) kill(pid[i], SIGKILL);
    for (int i = 0; i < hogs; i++) waitpid(pid[i], 0, 0);
    qsort(late, N, sizeof late[0], cmp);
    printf("%d hogs%s  late: median %3ld us  p99 %4ld us  max %5ld us\n",
           hogs, off ? " niced" : "      ",
           late[N / 2] / 1000, late[N * 99 / 100] / 1000, late[N - 1] / 1000);
    return 0;
}
```

---

## Slack, idle CPUs and hogs

```sh
gcc -O2 -Wall wakeup.c -o wakeup
./wakeup 0
./wakeup 0 slack
./wakeup 4 slack
./wakeup 4 +19 slack
```

```output
slack 50000 ns  0 hogs        late: median  93 us  p99 1194 us  max  3312 us
slack     1 ns  0 hogs        late: median  43 us  p99  611 us  max  3427 us
slack     1 ns  4 hogs        late: median  10 us  p99 1524 us  max  3765 us
slack     1 ns  4 hogs niced  late: median   8 us  p99   50 us  max  1984 us
```

- default timer slack (50 us) lets the kernel batch timers: median 93 us late
- slack 1 ns (`prctl(PR_SET_TIMERSLACK)`): median roughly halves
- with 4 hogs the median drops to 10 us: the CPU never idles, so there is no idle state to wake from
- hogs at nice 19: p99 falls to 50 us; the sleeper is owed service and preempts them quickly
- the millisecond worst cases change every run (the hypervisor schedules our vCPUs too)

---

## Three hogs, two CPUs: load balancing

```c migrate.c
// migrate.c: three CPU hogs on two CPUs, unpinned. The load balancer has to keep
// moving them around; /proc/<pid>/sched counts migrations and switches.
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static long field(pid_t pid, const char *key) {
    char path[64], line[256];
    snprintf(path, sizeof path, "/proc/%d/sched", pid);
    FILE *f = fopen(path, "r");
    long v = -1;
    while (f && fgets(line, sizeof line, f))
        if (strncmp(line, key, strlen(key)) == 0) v = (long)atof(strchr(line, ':') + 1);
    if (f) fclose(f);
    return v;
}

int main(void) {
    enum { N = 3 };
    pid_t pid[N];
    for (int i = 0; i < N; i++)
        if ((pid[i] = fork()) == 0)
            for (volatile unsigned long x = 0;; x++) ;
    sleep(3);
    for (int i = 0; i < N; i++)
        printf("hog %d: cpu %5ld ms  migrations %4ld  involuntary switches %5ld\n", i,
               field(pid[i], "se.sum_exec_runtime"), field(pid[i], "se.nr_migrations"),
               field(pid[i], "nr_involuntary_switches"));
    for (int i = 0; i < N; i++) kill(pid[i], SIGKILL);
    while (wait(0) > 0) ;
    return 0;
}
```

```sh
gcc -O2 -Wall migrate.c -o migrate && ./migrate
rm -f policy share pingpong wakeup migrate
```

```output
hog 0: cpu  2075 ms  migrations    5  involuntary switches   537
hog 1: cpu  2103 ms  migrations    5  involuntary switches   504
hog 2: cpu  1784 ms  migrations   13  involuntary switches   645
```

- 3 s on 2 CPUs: each hog got close to 2 s, about two thirds of a CPU
- only 5 to 13 migrations each: moving a task leaves its cache contents behind, so the balancer does it rarely
- with more CPUs than hogs (`nproc` above 3) there is nothing to balance and each gets a full 3 s

---

## Cheat sheet

- Linux schedules **threads** (tasks), from one run queue per CPU
- classes are strictly ordered: deadline, then real-time (`SCHED_FIFO`, `SCHED_RR`), then fair (`SCHED_OTHER`, `SCHED_BATCH`, `SCHED_IDLE`)
- unprivileged threads can only lower their own importance (higher nice, `SCHED_BATCH`, `SCHED_IDLE`)
- nice maps to a **weight** (nice 0 = 1024, about 1.25x per step); CPU share = weight / sum of weights
- nice matters only under contention, and with autogroup only within one session
- since Linux 6.6 the fair class is **EEVDF**: the eligible task with the earliest virtual deadline runs
- a context switch costs microseconds, more across CPUs
- wakeup latency depends on timer slack, idle states and load
- the load balancer moves tasks between CPUs, but rarely

Next: how a Linux system boots, from the boot ROM to init.
