// bench.c: time the kernels on 2048 elements (fits in the L1 cache).
// ns per 1000 elements, best of 200 batches.
#include "kernels.h"
#include <stdio.h>
#include <time.h>

enum { N = 2048, INNER = 100, BATCHES = 200 };
static float fa[N], fb[N], fc[N];
static int ia[N];
static uint8_t ua[N], ub[N], uc[N];
static volatile float fsink;
static volatile int isink;

float other(float x) { return x * 0.5f; }

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

#define BENCH(name, call) do {                                 \
        double best = 1e18;                                    \
        for (int b = 0; b < BATCHES; b++) {                    \
            double t = now_ns();                               \
            for (int k = 0; k < INNER; k++) { call; }          \
            t = now_ns() - t;                                  \
            if (t < best) best = t;                            \
        }                                                      \
        printf("%-10s %6.0f\n", name, best / INNER / N * 1000);\
    } while (0)

int main(void) {
    for (int i = 0; i < N; i++) {
        fa[i] = fb[i] = 1.0f + i % 7 * 1e-7f;
        fc[i] = 1.0f;
        ia[i] = ub[i] = uc[i] = i % 100;
    }
    BENCH("add", add(fa, fb, fc, N));
    BENCH("add_u8", add_u8(ua, ub, uc, N));
    BENCH("mul", mul(fc, fb, N));
    BENCH("clamp", clamp(fa, N, 1.5f));
    BENCH("clamp_all", clamp_all(fa, N, 1.5f));
    BENCH("sum_int", isink = sum_int(ia, N));
    BENCH("sum_float", fsink = sum_float(fa, N));
    BENCH("find", isink = find(ia, N, -1));
    return 0;
}
