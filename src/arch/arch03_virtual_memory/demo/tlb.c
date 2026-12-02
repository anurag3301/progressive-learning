// TLB reach: one load per page, pages visited in a random cycle, so every load
// needs a different translation. 4 KiB pages vs 2 MiB transparent huge pages.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <sys/mman.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static uint64_t rng = 88172645463325252ull;
static uint64_t xorshift(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

static long anon_huge_kb(void) {        /* how much of this process is in 2 MiB pages */
    FILE *f = fopen("/proc/self/smaps_rollup", "r");
    char line[256];
    long v = 0;
    while (fgets(line, sizeof line, f))
        if (sscanf(line, "AnonHugePages: %ld", &v) == 1) break;
    fclose(f);
    return v;
}

static double run(size_t pages, int huge, long *thp) {
    size_t len = pages * 4096, two = 2ul << 20;
    size_t span = (len + two - 1) & ~(two - 1);              /* whole 2 MiB pages */
    char *raw = mmap(NULL, span + two, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    char *buf = (char *)(((uintptr_t)raw + two - 1) & ~(uintptr_t)(two - 1));
    madvise(buf, span, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE);
    size_t *perm = malloc(pages * sizeof *perm);
    for (size_t i = 0; i < pages; i++) perm[i] = i;
    for (size_t i = pages - 1; i > 0; i--) {                 /* Sattolo: one single cycle */
        size_t j = xorshift() % i, t = perm[i];
        perm[i] = perm[j]; perm[j] = t;
    }
    /* one node per page, at a different cache line in each page (spreads the cache sets) */
    for (size_t i = 0; i < pages; i++) {
        size_t a = perm[i], b = perm[(i + 1) % pages];
        *(void **)(buf + a * 4096 + (a % 64) * 64) = buf + b * 4096 + (b % 64) * 64;
    }
    void *p = buf + perm[0] * 4096 + (perm[0] % 64) * 64;
    size_t loads = 8u << 20;
    for (size_t i = 0; i < pages; i++) p = *(void **)p;      /* warm up */
    double best = 1e9;
    for (int k = 0; k < 5; k++) {
        double t0 = now();
        for (size_t i = 0; i < loads; i++) p = *(void **)p;
        double t = now() - t0;
        if (t < best) best = t;
    }
    if ((uintptr_t)p == 1) puts("");                         /* keep p alive */
    *thp = anon_huge_kb();
    munmap(raw, span + two);
    free(perm);
    return best / loads * 1e9;
}

int main(void) {
    static const size_t counts[] = {16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384, 65536};
    printf("%7s %10s %9s %9s %9s\n", "pages", "span", "4K ns", "2M ns", "THP KiB");
    for (size_t i = 0; i < sizeof counts / sizeof *counts; i++) {
        size_t n = counts[i];
        long t4, t2;
        double a = run(n, 0, &t4), b = run(n, 1, &t2);
        printf("%7zu %6zu KiB %9.2f %9.2f %9ld\n", n, n * 4, a, b, t2);
    }
    return 0;
}
