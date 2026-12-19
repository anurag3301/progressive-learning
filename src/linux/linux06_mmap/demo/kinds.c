// kinds.c: the four kinds of mapping, and how /proc/self/maps shows each one.
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static void show(const char *what, void *p) {
    char line[512];
    FILE *f = fopen("/proc/self/maps", "r");
    unsigned long lo, hi;
    while (fgets(line, sizeof line, f))
        if (sscanf(line, "%lx-%lx", &lo, &hi) == 2 && (unsigned long)p >= lo && (unsigned long)p < hi)
            printf("%-15s %s", what, line);
    fclose(f);
}

int main(void) {
    long pg = sysconf(_SC_PAGE_SIZE);
    int fd = open("data.txt", O_RDWR | O_CREAT | O_TRUNC, 0644);
    write(fd, "hello, mmap\n", 12);

    void *fs = mmap(NULL, pg, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    void *fp = mmap(NULL, pg, PROT_READ | PROT_WRITE, MAP_PRIVATE, fd, 0);
    void *as = mmap(NULL, pg, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    void *ap = mmap(NULL, pg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    close(fd);                       // the mappings stay valid after close

    printf("page size: %ld bytes\n", pg);
    show("file shared", fs);
    show("file private", fp);
    show("anon shared", as);
    show("anon private", ap);
    printf("anon private starts as zeros: %d %d\n", ((char *)ap)[0], ((char *)ap)[pg - 1]);
    printf("file shared reads the file: %.11s\n", (char *)fs);
    return 0;
}
