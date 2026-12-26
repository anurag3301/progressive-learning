// hand.c: the float sum with AVX2 intrinsics, chosen at run time.
#include <immintrin.h>
#include <stdio.h>
#include <time.h>

static float sum_scalar(const float *a, int n) {
    float s = 0;
    for (int i = 0; i < n; i++)
        s += a[i];
    return s;
}

__attribute__((target("avx2")))
static float sum_avx2(const float *a, int n) {
    __m256 v0 = _mm256_setzero_ps();         // 8 floats each
    __m256 v1 = _mm256_setzero_ps();
    int i = 0;
    for (; i + 16 <= n; i += 16) {           // 16 per step
        v0 = _mm256_add_ps(v0, _mm256_loadu_ps(a + i));
        v1 = _mm256_add_ps(v1, _mm256_loadu_ps(a + i + 8));
    }
    float part[8], s = 0;
    _mm256_storeu_ps(part, _mm256_add_ps(v0, v1));
    for (int k = 0; k < 8; k++)              // 8 partial sums
        s += part[k];
    for (; i < n; i++)                       // the leftovers
        s += a[i];
    return s;
}

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

static float a[4099];                        // not a multiple of 16

static void run(const char *name, float (*f)(const float *, int)) {
    double best = 1e18;
    volatile float s = 0;
    for (int b = 0; b < 200; b++) {
        double t = now_ns();
        for (int k = 0; k < 50; k++)
            s = f(a, 4099);
        t = now_ns() - t;
        if (t < best)
            best = t;
    }
    printf("%-7s sum %.1f   %4.0f ns per 1000 floats\n",
           name, s, best / 50 / 4099 * 1000);
}

int main(void) {
    for (int i = 0; i < 4099; i++)
        a[i] = 0.5f;
    run("scalar", sum_scalar);
    if (__builtin_cpu_supports("avx2"))      // ask the CPU first
        run("avx2", sum_avx2);
    else
        puts("no AVX2 on this CPU");
    return 0;
}
