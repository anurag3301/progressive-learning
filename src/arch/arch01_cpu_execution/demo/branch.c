// arch01: the sorted-vs-unsorted branch benchmark.
// Same data, same loop, same result. Only the order of the elements changes.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 32768

static int cmp(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

// The hot loop: one data-dependent branch per element.
__attribute__((noinline, noipa)) long long sum_big(const int *data, int n) {
    long long sum = 0;
    for (int i = 0; i < n; i++)
        if (data[i] >= 128)
            sum += data[i];
    return sum;
}

int main(int argc, char **argv) {
    int sorted = argc > 1 && argv[1][0] == 's';
    int reps = argc > 2 ? atoi(argv[2]) : 10000;
    static int data[N];
    srand(1);
    for (int i = 0; i < N; i++)
        data[i] = rand() % 256;          // values 0..255, half of them >= 128
    if (sorted)
        qsort(data, N, sizeof data[0], cmp);

    double t0 = now();
    long long sum = 0;
    for (int r = 0; r < reps; r++)
        sum += sum_big(data, N);
    double t1 = now();
    printf("%-8s %.3f s   sum=%lld\n", sorted ? "sorted" : "unsorted", t1 - t0, sum);
    return 0;
}
