// tools03: an off-by-one read on a STACK array. ASan sees it, Valgrind does not.
#include <stdio.h>

static int sum(const int *a, int n) {
    int s = 0;
    for (int i = 0; i <= n; i++)    // BUG: reads a[n]
        s += a[i];
    return s;
}

int main(void) {
    int a[4] = {1, 2, 3, 4};
    printf("sum %d\n", sum(a, 4));
    return 0;
}
