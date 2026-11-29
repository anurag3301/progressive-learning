#define _GNU_SOURCE
#include <stdio.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1e9 + ts.tv_nsec;
}

__attribute__((noinline)) static long plain(long x) { return x + 1; }

int main(void) {
    enum { N = 1000000 };
    volatile long sink = 0;
    struct timespec ts;

    double t0 = now();
    for (int i = 0; i < N; i++) sink += plain(i);
    double t1 = now();
    for (int i = 0; i < N; i++) { clock_gettime(CLOCK_MONOTONIC, &ts); sink += ts.tv_nsec; }
    double t2 = now();
    for (int i = 0; i < N; i++) sink += syscall(SYS_getppid);
    double t3 = now();

    printf("function call        : %6.1f ns\n", (t1 - t0) / N);
    printf("clock_gettime (vDSO) : %6.1f ns\n", (t2 - t1) / N);
    printf("getppid (syscall)    : %6.1f ns\n", (t3 - t2) / N);
    return 0;
}
