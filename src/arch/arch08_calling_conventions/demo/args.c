/* Eight integer arguments: x86-64 has six argument registers, AArch64 has eight. */
__attribute__((noinline))
long sum8(long a, long b, long c, long d, long e, long f, long g, long h) {
    return a + b + c + d + e + f + g + h;
}

__attribute__((noinline))
double scale(long n, double x, double y) {   /* integer and floating point */
    return n * x + y;
}

long caller(void) {
    return sum8(1, 2, 3, 4, 5, 6, 7, 8) + 1;
}
