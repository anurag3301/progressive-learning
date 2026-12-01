// Same 64 MiB, same number of loads, independent of each other. Only the ORDER differs.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    size_t n = 16u << 20;
    int *a = malloc(n * sizeof(int));
    uint32_t *idx = malloc(n * sizeof(uint32_t));
    for (size_t i = 0; i < n; i++) { a[i] = 1; idx[i] = (uint32_t)i; }
    uint64_t r = 88172645463325252ull;
    printf("%-12s %10s\n", "order", "best ms");
    for (int mode = 0; mode < 2; mode++) {
        if (mode == 1)                                     /* Fisher-Yates shuffle */
            for (size_t i = n - 1; i > 0; i--) {
                r ^= r << 13; r ^= r >> 7; r ^= r << 17;
                size_t j = r % (i + 1);
                uint32_t t = idx[i]; idx[i] = idx[j]; idx[j] = t;
            }
        double b = 1e9;
        long s = 0;
        for (int k = 0; k < 5; k++) {
            double t0 = now();
            for (size_t i = 0; i < n; i++) s += a[idx[i]];
            double t = now() - t0;
            if (t < b) b = t;
        }
        printf("%-12s %10.1f%s\n", mode ? "random" : "sequential", b * 1e3, s == 12345 ? "!" : "");
    }
    return 0;
}
