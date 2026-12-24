#include <emmintrin.h>
#include <stdint.h>
#include <stdio.h>

void call_aligned(void);
void call_misaligned(void);

void show(void) {
    volatile __m128i v = _mm_set1_epi32(42);   /* a 16-byte local */
    printf("  address of v ends in 0x%x\n", (unsigned)((uintptr_t)&v & 15));
}

int main(void) {
    setbuf(stdout, NULL);
    puts("aligned call:");
    call_aligned();
    puts("misaligned call:");
    call_misaligned();
    return 0;
}
