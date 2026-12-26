// order.c: float addition depends on the order.
#include "kernels.h"
#include <stdio.h>

static float a[1 << 20];

float other(float x) { return x; }

int main(void) {
    float x = 1e8f, y = -1e8f, z = 1.0f;
    printf("(x + y) + z = %g\n", (x + y) + z);
    printf("x + (y + z) = %g\n", x + (y + z));
    for (int i = 0; i < 1 << 20; i++)
        a[i] = 0.1f;
    printf("sum of 1048576 x 0.1 = %.2f\n", sum_float(a, 1 << 20));
    return 0;
}
