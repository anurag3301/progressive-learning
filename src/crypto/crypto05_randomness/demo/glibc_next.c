// glibc_next.c: predict glibc rand() from its own earlier outputs, without the seed.
// glibc's rand() is an additive feedback generator: each output is (almost exactly)
// the sum of the outputs 31 and 3 places back, modulo 2^31.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(void) {
    srand((unsigned)time(NULL) ^ 0x5eed);   // the attacker never learns this
    enum { N = 1000 };
    static int o[N];
    for (int i = 0; i < N; i++)
        o[i] = rand();
    int exact = 0, off_by_one = 0, wrong = 0;
    for (int i = 31; i < N; i++) {
        int guess = (o[i - 31] + o[i - 3]) & 0x7fffffff;
        if (guess == o[i]) exact++;
        else if (((guess + 1) & 0x7fffffff) == o[i]) off_by_one++;
        else wrong++;
    }
    printf("predicted %d outputs: %d exact, %d off by one, %d wrong\n",
           N - 31, exact, off_by_one, wrong);
    printf("o[40] = %d, guess = %d\n", o[40], (o[9] + o[37]) & 0x7fffffff);
    return 0;
}
