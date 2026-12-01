// Pointer chasing: every load needs the previous one, so we measure latency.
// Nodes are one cache line (64 bytes) apart, linked in a random cycle (Sattolo),
// so the hardware prefetcher cannot guess the next address.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <string.h>
#include <sys/mman.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static uint64_t rng = 88172645463325252ull;
static uint64_t xorshift(void) {
    rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17;
    return rng;
}

int main(int argc, char **argv) {
    int huge = argc > 1 && strcmp(argv[1], "huge") == 0;     /* ask for 2 MiB pages */
    printf("%-12s %10s   (%s pages)\n", "working set", "ns / load", huge ? "2 MiB" : "4 KiB");
    static const size_t sizes[] = {4, 8, 16, 32, 48, 64, 128, 256, 512, 1024, 2048, 3072, 4096, 8192,
                                   16384, 24576, 32768, 65536, 131072, 262144, 524288};
    for (size_t si = 0; si < sizeof sizes / sizeof *sizes; si++) {
        size_t kib = sizes[si];
        size_t lines = kib * 1024 / 64;
        char *buf = aligned_alloc(huge ? 2u << 20 : 64, (lines * 64 + (2u << 20) - 1) & ~((size_t)(2u << 20) - 1));
        if (huge) madvise(buf, lines * 64, MADV_HUGEPAGE);
        size_t *perm = malloc(lines * sizeof(size_t));
        for (size_t i = 0; i < lines; i++) perm[i] = i;
        for (size_t i = lines - 1; i > 0; i--) {        /* Sattolo: one single cycle */
            size_t j = xorshift() % i;
            size_t t = perm[i]; perm[i] = perm[j]; perm[j] = t;
        }
        for (size_t i = 0; i < lines; i++)
            *(void **)(buf + perm[i] * 64) = buf + perm[(i + 1) % lines] * 64;
        void *p = buf + perm[0] * 64;
        size_t loads = kib <= 8192 ? 20u << 20 : 4u << 20;
        for (size_t i = 0; i < lines && i < loads; i++) p = *(void **)p;   /* warm up */
        double b = 1e9;
        for (int k = 0; k < 5; k++) {
            double t0 = now();
            for (size_t i = 0; i < loads; i++) p = *(void **)p;
            double t = now() - t0;
            if (t < b) b = t;
        }
        printf("%8zu KiB %10.2f%s\n", kib, b / loads * 1e9, (uintptr_t)p == 1 ? " " : "");
        free(buf); free(perm);
    }
    return 0;
}
