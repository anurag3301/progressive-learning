// Sum an N x N int matrix, row by row and column by column. Same work, same data.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

__attribute__((noinline)) long sum_rows(const int *a, int n) {
    long s = 0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            s += a[(size_t)i * n + j];
    return s;
}

__attribute__((noinline)) long sum_cols(const int *a, int n) {
    long s = 0;
    for (int j = 0; j < n; j++)
        for (int i = 0; i < n; i++)
            s += a[(size_t)i * n + j];
    return s;
}

static volatile long sink;

static double best(long (*f)(const int *, int), const int *a, int n, int reps) {
    double b = 1e9;
    for (int k = 0; k < 5; k++) {
        double t0 = now();
        for (int r = 0; r < reps; r++) sink = f(a, n);
        double t = (now() - t0) / reps;
        if (t < b) b = t;
    }
    return b;
}

int main(int argc, char **argv) {
    printf("%6s %9s %12s %12s %12s %7s\n", "N", "matrix", "rows ms", "cols ms", "cols ns/el", "ratio");
    for (int ai = 1; ai < argc; ai++) {
        int n = atoi(argv[ai]);
        size_t total = (size_t)n * n;
        int *a = malloc(total * sizeof(int));
        for (size_t i = 0; i < total; i++) a[i] = (int)(i & 7);
        int reps = (int)(64000000 / total);
        if (reps < 1) reps = 1;
        double tr = best(sum_rows, a, n, reps);
        double tc = best(sum_cols, a, n, reps);
        printf("%6d %6zu KiB %12.3f %12.3f %12.2f %6.1fx\n", n, total * 4 / 1024,
               tr * 1e3, tc * 1e3, tc / total * 1e9, tc / tr);
        free(a);
    }
    return 0;
}
