// Major vs minor faults on a file mapping. A page that is already in the page
// cache costs a minor fault; one that must be read from disk costs a major fault.
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/resource.h>

static void faults(long *mn, long *mj) {
    struct rusage ru;
    getrusage(RUSAGE_SELF, &ru);
    *mn = ru.ru_minflt; *mj = ru.ru_majflt;
}

static void pass(const char *what, const char *path, size_t len) {
    int fd = open(path, O_RDONLY);
    char *p = mmap(NULL, len, PROT_READ, MAP_PRIVATE, fd, 0);
    madvise(p, len, MADV_RANDOM);                /* no read-ahead: one fault per page */
    long mn0, mj0, mn1, mj1;
    faults(&mn0, &mj0);
    volatile long sum = 0;
    for (size_t i = 0; i < len; i += 4096) sum += p[i];
    faults(&mn1, &mj1);
    printf("%-24s minor %5ld   major %5ld\n", what, mn1 - mn0, mj1 - mj0);
    munmap(p, len);
    close(fd);
}

int main(int argc, char **argv) {
    const char *path = argc > 1 ? argv[1] : "data.bin";
    size_t len = 16ul << 20;                                 /* 16 MiB = 4096 pages */
    int fd = open(path, O_RDWR | O_CREAT | O_TRUNC, 0644);
    char *buf = malloc(1 << 20);
    for (int i = 0; i < (1 << 20); i++) buf[i] = (char)i;
    for (int k = 0; k < 16; k++)
        if (write(fd, buf, 1 << 20) != 1 << 20) return 1;
    fsync(fd);                                               /* clean pages can be dropped */
    posix_fadvise(fd, 0, len, POSIX_FADV_DONTNEED);          /* evict them from the page cache */
    close(fd);
    pass("cold (not in page cache)", path, len);
    pass("warm (in page cache)", path, len);
    unlink(path);
    free(buf);
    return 0;
}
