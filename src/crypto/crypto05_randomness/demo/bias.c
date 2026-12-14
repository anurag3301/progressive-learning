// bias.c: a random byte % 100 is not uniform; rejection sampling fixes it.
#include <stdio.h>
#include <sys/random.h>

enum { N = 10000000 };
static unsigned char buf[65536];

static unsigned char next_byte(void) {
    static size_t pos = sizeof buf;
    if (pos == sizeof buf) {
        if (getrandom(buf, sizeof buf, 0) != (ssize_t)sizeof buf) return 0;
        pos = 0;
    }
    return buf[pos++];
}

int main(void) {
    static long naive[100], fair[100];
    for (long i = 0; i < N; i++)
        naive[next_byte() % 100]++;
    for (long i = 0; i < N; i++) {
        unsigned char b;
        do b = next_byte(); while (b >= 200);   // 200 = largest multiple of 100 <= 256
        fair[b % 100]++;
    }
    double lo = 0, hi = 0, flo = 0, fhi = 0;
    for (int v = 0; v < 56; v++) { lo += naive[v]; flo += fair[v]; }
    for (int v = 56; v < 100; v++) { hi += naive[v]; fhi += fair[v]; }
    printf("byte %% 100, %d draws:      0..55 avg %.0f   56..99 avg %.0f\n", N, lo / 56, hi / 44);
    printf("rejection (b < 200), %d:  0..55 avg %.0f   56..99 avg %.0f\n", N, flo / 56, fhi / 44);
    printf("uniform would be %d per value\n", N / 100);
    return 0;
}
