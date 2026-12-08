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
