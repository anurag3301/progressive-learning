// sizes.c: add() on arrays of growing size, ns per 1000 elements.
#include "kernels.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

float other(float x) { return x; }

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

int main(void) {
    for (int kb = 12; kb <= 98304; kb *= 8) {      // all 3 arrays
        int n = kb * 1024 / 3 / 4;
        size_t bytes = ((size_t)n * 4 + 63) / 64 * 64;
        float *a = aligned_alloc(64, bytes);
        float *b = aligned_alloc(64, bytes);
        float *c = aligned_alloc(64, bytes);
        memset(a, 0, bytes); memset(b, 0, bytes); memset(c, 0, bytes);
        int inner = 8000000 / n + 1;
        double best = 1e18;
        for (int r = 0; r < 12; r++) {
            double t = now_ns();
            for (int k = 0; k < inner; k++)
                add(a, b, c, n);
            t = (now_ns() - t) / inner / n * 1000;
            if (t < best)
                best = t;
        }
        printf("%6d KB  %5.0f\n", kb, best);
        free(a); free(b); free(c);
    }
    return 0;
}
