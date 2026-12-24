/* A call to step through in GDB, one instruction at a time. */
#include <stdio.h>

__attribute__((noinline))
long add3(long a, long b, long c) {
    long t = a + b;
    return t + c;
}

int main(void) {
    long r = add3(10, 20, 30);
    printf("%ld\n", r);
    return 0;
}
