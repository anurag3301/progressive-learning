// kernels.c: small loops. Some can be vectorized, some cannot.
#include "kernels.h"

void add(float *restrict a, const float *restrict b,
         const float *restrict c, int n) {
    for (int i = 0; i < n; i++)          // independent steps
        a[i] = b[i] + c[i];
}

void add1024(float *restrict a, const float *restrict b,
             const float *restrict c) {
    for (int i = 0; i < 1024; i++)       // the same, n is known
        a[i] = b[i] + c[i];
}

void add_u8(uint8_t *restrict a, const uint8_t *restrict b,
            const uint8_t *restrict c, int n) {
    for (int i = 0; i < n; i++)          // 1-byte elements
        a[i] = b[i] + c[i];
}

void mul(float *a, const float *b, int n) {
    for (int i = 0; i < n; i++)          // a and b may overlap
        a[i] *= b[i];
}

void clamp(float *a, int n, float hi) {
    for (int i = 0; i < n; i++)          // stores only sometimes
        if (a[i] > hi)
            a[i] = hi;
}

void clamp_all(float *a, int n, float hi) {
    for (int i = 0; i < n; i++)          // stores always
        a[i] = a[i] > hi ? hi : a[i];
}

int sum_int(const int *a, int n) {
    int s = 0;
    for (int i = 0; i < n; i++)          // integer reduction
        s += a[i];
    return s;
}

float sum_float(const float *a, int n) {
    float s = 0;
    for (int i = 0; i < n; i++)          // float reduction
        s += a[i];
    return s;
}

void prefix(float *a, int n) {
    for (int i = 1; i < n; i++)          // needs the step before
        a[i] += a[i - 1];
}

int find(const int *a, int n, int x) {
    for (int i = 0; i < n; i++)          // may stop early
        if (a[i] == x)
            return i;
    return -1;
}

void apply(float *a, int n) {
    for (int i = 0; i < n; i++)          // unknown function
        a[i] = other(a[i]);
}
