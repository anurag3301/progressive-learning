// clones.c: let GCC build two versions and pick one at load time.
#include <stdio.h>

__attribute__((target_clones("avx2", "default")))
void scale(float *a, int n, float k) {
    for (int i = 0; i < n; i++)
        a[i] *= k;
}

int main(void) {
    float a[10] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    scale(a, 10, 3);
    printf("%g %g %g\n", a[0], a[1], a[9]);
    return 0;
}
