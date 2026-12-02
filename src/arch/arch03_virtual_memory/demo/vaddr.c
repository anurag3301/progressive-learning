// Where things live in a process, and how x86-64 4-level paging splits each
// virtual address: 9 bits per table level (512 entries) + a 12-bit page offset.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

int global = 42;                       /* .data */

static void decode(const char *name, const void *p) {
    uintptr_t va = (uintptr_t)p;
    printf("%-7s %012lx  pml4 %3lu  pdpt %3lu  pd %3lu  pt %3lu  off %4lu\n", name, va,
           (va >> 39) & 511, (va >> 30) & 511, (va >> 21) & 511, (va >> 12) & 511, va & 4095);
}

int main(void) {
    int local = 7;                     /* stack */
    int *heap = malloc(sizeof *heap);  /* heap (small malloc: brk) */
    decode("code", (void *)main);
    decode("global", &global);
    decode("heap", heap);
    decode("libc", (void *)printf);
    decode("stack", &local);

    /* this process's own memory map, filtered to the interesting lines */
    FILE *f = fopen("/proc/self/maps", "r");
    char line[512];
    while (fgets(line, sizeof line, f))
        if (strstr(line, "vaddr") || strstr(line, "[heap]") || strstr(line, "[stack]") ||
            strstr(line, "[vdso]") || (strstr(line, "libc.so") && strstr(line, "r-xp")))
            fputs(line, stdout);
    fclose(f);
    free(heap);
    return 0;
}
