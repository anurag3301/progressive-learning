// prog.c: a small program whose ELF file we take apart.
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int add(int a, int b);            // defined in util.c: the linker must patch the call
extern int calls;                 // also defined in util.c

int counter = 42;                 // initialized data   -> .data
static char scratch[4096];        // zero-initialized   -> .bss (no bytes in the file)
const char greeting[] = "hello, ELF";   // read-only data -> .rodata

static void show_maps(void) {     // where did the kernel map our file?
    char exe[256], line[512];
    ssize_t n = readlink("/proc/self/exe", exe, sizeof exe - 1);
    exe[n > 0 ? n : 0] = '\0';
    const char *base = strrchr(exe, '/') ? strrchr(exe, '/') + 1 : exe;
    FILE *f = fopen("/proc/self/maps", "r");
    while (fgets(line, sizeof line, f)) {
        char range[64], perms[8], off[16], path[256] = "";
        sscanf(line, "%63s %7s %15s %*s %*s %255s", range, perms, off, path);
        if (strcmp(path, exe) == 0)          // our own mappings; print the file name only
            printf("  %s %s offset %s  %s\n", range, perms, off, base);
    }
    fclose(f);
}

int main(void) {
    scratch[0] = 1;
    counter = add(counter, 1);
    printf("%s: counter = %d, calls = %d\n", greeting, counter, calls);
    printf("main     %p  (.text)\n", (void *)main);
    printf("greeting %p  (.rodata)\n", (void *)greeting);
    printf("counter  %p  (.data)\n", (void *)&counter);
    printf("scratch  %p  (.bss)\n", (void *)scratch);
    printf("mappings of this file in /proc/self/maps:\n");
    show_maps();
    return 0;
}
