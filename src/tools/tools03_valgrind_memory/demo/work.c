// tools03: the same work timed natively, under ASan and under Valgrind.
// Many small allocations plus plain arithmetic; it prints its own wall time.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(void) {
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    long sum = 0;
    for (int round = 0; round < 200; round++) {
        int *v[1000];
        for (int i = 0; i < 1000; i++) {
            v[i] = malloc(64 * sizeof(int));
            for (int j = 0; j < 64; j++)
                v[i][j] = i + j;
        }
        for (int i = 0; i < 1000; i++) {
            for (int j = 0; j < 64; j++)
                sum += v[i][j];
            free(v[i]);
        }
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double ms = (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6;
    printf("sum %ld, %.1f ms\n", sum, ms);
    return 0;
}
