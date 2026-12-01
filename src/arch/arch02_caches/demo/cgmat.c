// One pass over a 1024 x 1024 int matrix (4 MiB), for cachegrind: rows or cols.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define N 1024

__attribute__((noinline)) long sum_rows(const int *a) {
    long s = 0;
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            s += a[i * N + j];
    return s;
}

__attribute__((noinline)) long sum_cols(const int *a) {
    long s = 0;
    for (int j = 0; j < N; j++)
        for (int i = 0; i < N; i++)
            s += a[i * N + j];
    return s;
}

int main(int argc, char **argv) {
    int *a = malloc(N * N * sizeof(int));
    for (int i = 0; i < N * N; i++) a[i] = 1;
    long s = argc > 1 && strcmp(argv[1], "cols") == 0 ? sum_cols(a) : sum_rows(a);
    printf("sum = %ld\n", s);
    return 0;
}
