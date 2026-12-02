// Demand paging: mmap reserves address space (VSZ), but RAM (RSS) is only
// used when a page is first touched. Every first touch is a minor page fault.
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/mman.h>
#include <sys/resource.h>

static long status_kb(const char *key) {          /* VmSize / VmRSS from /proc/self/status */
    FILE *f = fopen("/proc/self/status", "r");
    char line[256];
    long v = -1;
    while (fgets(line, sizeof line, f))
        if (strncmp(line, key, strlen(key)) == 0) v = atol(line + strlen(key));
    fclose(f);
    return v;
}

static long minflt(void) {
    struct rusage ru;
    getrusage(RUSAGE_SELF, &ru);
    return ru.ru_minflt;
}

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static long f0;
static void report(const char *what) {
    long f = minflt();
    printf("%-22s VSZ %7ld KiB  RSS %6ld KiB  minflt %+6ld\n",
           what, status_kb("VmSize:"), status_kb("VmRSS:"), f - f0);
    f0 = minflt();      /* reading /proc/self/status can fault too: start counting after it */
}

int main(int argc, char **argv) {
    size_t len = 256ul << 20;                       /* 256 MiB = 65536 pages of 4 KiB */
    int huge = argc > 1 && strcmp(argv[1], "huge") == 0;
    f0 = minflt();
    report("start");
    /* over-allocate by 2 MiB so the region can start on a 2 MiB boundary */
    char *raw = mmap(NULL, len + (2ul << 20), PROT_READ | PROT_WRITE,
                     MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (raw == MAP_FAILED) { perror("mmap"); return 1; }
    char *p = (char *)(((unsigned long)raw + (2ul << 20) - 1) & ~((2ul << 20) - 1));
    if (huge) madvise(p, len, MADV_HUGEPAGE);
    report("mmap 256 MiB");

    volatile long sum = 0;
    for (size_t i = 0; i < len; i += 4096) sum += p[i];        /* read every page */
    report("read every page");

    double t0 = now();
    for (size_t i = 0; i < len; i += 4096) p[i] = 1;            /* first write */
    double t1 = now();
    report("write every page");

    for (size_t i = 0; i < len; i += 4096) p[i] = 2;            /* second write */
    double t2 = now();
    report("write again");

    madvise(p, len, MADV_DONTNEED);                              /* give the RAM back */
    report("MADV_DONTNEED");
    printf("first write pass %.1f ms, second pass %.2f ms\n", (t1 - t0) * 1e3, (t2 - t1) * 1e3);
    return 0;
}
