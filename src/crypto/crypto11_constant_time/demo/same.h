// crypto11: two ways to compare a secret with a guess, and a stopwatch.
#include <stdio.h>
#include <string.h>
#include <time.h>

// (noipa: the compiler must really make every call, even if nobody uses the answer)
// stops at the first difference
__attribute__((noipa)) int same_early(const char *a, const char *b, int n) {
    for (int i = 0; i < n; i++)
        if (a[i] != b[i])
            return 0;
    return 1;
}

// always looks at everything, and decides at the end
__attribute__((noipa)) int same_steady(const char *a, const char *b, int n) {
    unsigned char diff = 0;
    for (int i = 0; i < n; i++)
        diff |= a[i] ^ b[i];
    return diff == 0;
}

typedef int (*compare)(const char *, const char *, int);

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

// nanoseconds for one compare: 1000 calls per try, and the best of many tries
static double measure(compare same, const char *secret, const char *guess, int n) {
    double best = 1e18;
    for (int t = 0; t < 300; t++) {
        double a = now_ns();
        for (int k = 0; k < 1000; k++) {
            same(secret, guess, n);
            __builtin_ia32_lfence();    // x86: finish this call before the next one starts
        }
        double b = now_ns();
        if (b - a < best)
            best = b - a;
    }
    return best / 1000;
}
