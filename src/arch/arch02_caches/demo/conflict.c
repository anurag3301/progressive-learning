// Chase K lines laid out `stride` bytes apart. With stride 4096 every line maps to the
// same L1 set (64 sets x 64 bytes = 4096), so more than 12 of them cannot all stay in L1.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static double chase(size_t stride, int k) {
    char *buf = aligned_alloc(4096, stride * (size_t)k + 4096);
    for (int i = 0; i < k; i++)
        *(void **)(buf + i * stride) = buf + ((i + 1) % k) * stride;
    void *p = buf;
    size_t loads = 50u << 20;
    for (int i = 0; i < 1000; i++) p = *(void **)p;
    double b = 1e9;
    for (int r = 0; r < 5; r++) {
        double t0 = now();
        for (size_t i = 0; i < loads; i++) p = *(void **)p;
        double t = now() - t0;
        if (t < b) b = t;
    }
    free(buf);
    return b / loads * 1e9 + ((uintptr_t)p == 1 ? 1e-12 : 0);
}

int main(void) {
    printf("%7s %18s %18s\n", "lines", "stride 4096 (ns)", "stride 4160 (ns)");
    int ks[] = {4, 8, 12, 13, 16, 24, 32, 64};
    for (int i = 0; i < 8; i++)
        printf("%7d %18.2f %18.2f\n", ks[i], chase(4096, ks[i]), chase(4160, ks[i]));
    return 0;
}
