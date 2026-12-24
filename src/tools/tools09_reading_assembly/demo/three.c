/* Three small functions to read in assembly. */

/* 1. arithmetic only */
int mix(int a, int b) {
    return a * 5 + b - 3;
}

/* 2. a decision */
int clamp(int x, int hi) {
    if (x > hi)
        return hi;
    return x;
}

/* 3. a loop over memory */
long sum(const int *a, long n) {
    long s = 0;
    for (long i = 0; i < n; i++)
        s += a[i];
    return s;
}
