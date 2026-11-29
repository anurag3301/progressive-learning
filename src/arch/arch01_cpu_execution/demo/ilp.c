// arch01: instruction-level parallelism. The same additions, as one long
// dependency chain or as four independent chains. Built without -ffast-math,
// so the compiler may not reorder the floating-point additions itself.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 4096                 // 32 KiB of doubles: stays in the L1/L2 cache
#define REPS 100000

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

__attribute__((noinline, noipa)) double sum1(const double *a, int n) {
    double s = 0;
    for (int i = 0; i < n; i++)
        s += a[i];             // every add waits for the previous one
    return s;
}

__attribute__((noinline, noipa)) double sum4(const double *a, int n) {
    double s0 = 0, s1 = 0, s2 = 0, s3 = 0;
    for (int i = 0; i < n; i += 4) {
        s0 += a[i];            // four chains that do not depend on each other
        s1 += a[i + 1];
        s2 += a[i + 2];
        s3 += a[i + 3];
    }
    return (s0 + s1) + (s2 + s3);
}

int main(void) {
    static double a[N];
    for (int i = 0; i < N; i++)
        a[i] = (i % 10) * 0.5;

    double t0 = now(), r1 = 0;
    for (int r = 0; r < REPS; r++) r1 += sum1(a, N);
    double t1 = now(), r4 = 0;
    for (int r = 0; r < REPS; r++) r4 += sum4(a, N);
    double t2 = now();

    double adds = (double)N * REPS;
    printf("1 chain : %.3f s  %.2f ns per add  (result %.0f)\n", t1 - t0, (t1 - t0) / adds * 1e9, r1);
    printf("4 chains: %.3f s  %.2f ns per add  (result %.0f)\n", t2 - t1, (t2 - t1) / adds * 1e9, r4);
    return 0;
}
