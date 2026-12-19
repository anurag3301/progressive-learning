// bigalloc.c: glibc malloc serves big requests (>= 128 KiB by default) with mmap.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    write(2, "--- main starts\n", 16);   // a marker in strace's output (stderr)
    char *small = malloc(64 * 1024);     // from the heap (brk)
    char *big = malloc(1024 * 1024);     // its own mmap
    memset(small, 1, 64 * 1024);
    memset(big, 1, 1024 * 1024);
    fprintf(stderr, "small = %p, big = %p\n", (void *)small, (void *)big);
    free(big);                           // munmap: back to the kernel at once
    free(small);                         // stays in the heap for reuse
    write(2, "--- main ends\n", 14);
    return 0;
}
