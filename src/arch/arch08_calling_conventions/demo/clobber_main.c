#include <stdio.h>
#include <stdlib.h>

long bad_twice(long x);
long good_twice(long x);

__attribute__((noinline))
long total(long (*fn)(long), long start) {
    long r = fn(7);
    return start + r;           /* start must survive the call */
}

int main(void) {
    long start = atol("1000");
    printf("good: 1000 + 2*7 = %ld\n", total(good_twice, start));
    printf("bad:  1000 + 2*7 = %ld\n", total(bad_twice, start));
    return 0;
}
