// Array of structs vs struct of arrays: sum one field of 4 Mi particles.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

struct particle { float x, y, z, vx, vy, vz; int id; char name[36]; };   /* 64 bytes */

#define N (4u << 20)

__attribute__((noinline)) float sum_aos(const struct particle *p) {
    float s = 0;
    for (size_t i = 0; i < N; i++) s += p[i].x;
    return s;
}
__attribute__((noinline)) float sum_soa(const float *x) {
    float s = 0;
    for (size_t i = 0; i < N; i++) s += x[i];
    return s;
}

int main(void) {
    struct particle *p = calloc(N, sizeof *p);
    float *x = calloc(N, sizeof *x);
    for (size_t i = 0; i < N; i++) { p[i].x = 1; x[i] = 1; }
    printf("sizeof(struct particle) = %zu\n", sizeof(struct particle));
    double ba = 1e9, bs = 1e9;
    volatile float sink;
    for (int k = 0; k < 7; k++) {
        double t0 = now(); sink = sum_aos(p); double t1 = now(); sink = sum_soa(x); double t2 = now();
        if (t1 - t0 < ba) ba = t1 - t0;
        if (t2 - t1 < bs) bs = t2 - t1;
    }
    printf("(sink %g)\n", (double)sink);
    printf("AoS: %7.2f ms   (reads 256 MiB of lines)\n", ba * 1e3);
    printf("SoA: %7.2f ms   (reads  16 MiB)\n", bs * 1e3);
    return 0;
}
