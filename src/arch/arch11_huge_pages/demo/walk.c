// arch11: hop through memory in random order, with small pages or with huge ones.
//   ./walk MB small|huge          one stop in every 4 KiB page
//   ./walk MB small|huge all      a stop in every 64-byte line
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <time.h>

#define HUGE (2ul << 20)

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static size_t rnd(void) {                       // xorshift: a small random generator
    static uint64_t x = 88172645463325252ull;
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    return x;
}

static long huge_mb(void) {                     // how much of us really is in huge pages?
    FILE *f = fopen("/proc/self/smaps_rollup", "r");
    char line[256];
    long kb = 0;
    while (f && fgets(line, sizeof line, f))
        if (sscanf(line, "AnonHugePages: %ld", &kb) == 1) break;
    if (f) fclose(f);
    return kb / 1024;
}

int main(int argc, char **argv) {
    size_t len = strtoul(argc > 1 ? argv[1] : "64", 0, 10) << 20;
    int huge = argc > 2 && !strcmp(argv[2], "huge");

    // book the memory, starting at a multiple of 2 MiB
    char *raw = mmap(0, len + HUGE, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (raw == MAP_FAILED) return 1;
    char *mem = (char *)(((uintptr_t)raw + HUGE - 1) & ~(HUGE - 1));

    madvise(mem, len, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE);

    struct rusage r0, r1;
    getrusage(RUSAGE_SELF, &r0);
    double t0 = now();
    memset(mem, 1, len);                        // touch everything once
    double touch = now() - t0;
    getrusage(RUSAGE_SELF, &r1);

    // a treasure hunt: every stop holds the place of the next one
    size_t step = argc > 3 ? 64 : 4096, n = len / step;
    size_t *place = malloc(n * sizeof *place);
    for (size_t i = 0; i < n; i++)              // in every page, stop at another line
        place[i] = i * step + (step == 4096 ? i % 64 * 64 : 0);
    for (size_t i = n - 1; i > 0; i--) {        // shuffle the stops
        size_t j = rnd() % (i + 1), t = place[i];
        place[i] = place[j]; place[j] = t;
    }
    for (size_t i = 0; i < n; i++) *(size_t *)(mem + place[i]) = place[(i + 1) % n];

    size_t hops = 2000000, at = place[0];
    double best = 1e9;
    for (int round = 0; round < 5; round++) {
        double s = now();
        for (size_t i = 0; i < hops; i++) at = *(size_t *)(mem + at);
        double d = now() - s;
        if (d < best) best = d;
    }

    printf("%3zu MB %-5s  huge: %3ld MB  faults: %6ld  first touch: %4.0f ms  one hop: %5.1f ns%s\n",
           len >> 20, huge ? "huge" : "small", huge_mb(), r1.ru_minflt - r0.ru_minflt,
           touch * 1e3, best / hops * 1e9, at == len ? "!" : "");      // using at keeps the loop alive
    free(place);
}
