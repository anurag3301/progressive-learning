// Touch every s-th int of a 64 MiB array. One cache line holds 16 ints.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    size_t n = 16u << 20;                       /* 16 Mi ints = 64 MiB */
    int *a = malloc(n * sizeof(int));
    for (size_t i = 0; i < n; i++) a[i] = 1;
    printf("%7s %8s %10s %10s %10s\n", "stride", "bytes", "accesses", "best ms", "ns/access");
    for (size_t s = 1; s <= 256; s *= 2) {
        double b = 1e9;
        for (int k = 0; k < 7; k++) {
            double t0 = now();
            for (size_t i = 0; i < n; i += s) a[i] *= 3;
            double t = now() - t0;
            if (t < b) b = t;
        }
        printf("%7zu %8zu %10zu %10.2f %10.2f\n", s, s * 4, n / s, b * 1e3, b / (n / s) * 1e9);
    }
    printf("check %d\n", a[0] & 1);
    return 0;
}
