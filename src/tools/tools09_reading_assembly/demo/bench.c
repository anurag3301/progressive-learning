/* Runs sum() from three.c over 1000 ints, REPS times. */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

long sum(const int *a, long n);

int main(int argc, char **argv) {
    static int a[1000];
    long reps = argc > 1 ? atol(argv[1]) : 1, total = 0;
    for (int i = 0; i < 1000; i++)
        a[i] = i;
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    for (long r = 0; r < reps; r++) {
        a[0] = (int)r;                 /* a new input every time */
        total += sum(a, 1000);
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double ns = (t1.tv_sec - t0.tv_sec) * 1e9 + (t1.tv_nsec - t0.tv_nsec);
    printf("total %ld, %.2f ns per element\n", total, ns / (1000.0 * reps));
    return 0;
}
