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
