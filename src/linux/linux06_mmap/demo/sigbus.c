// sigbus.c: map two pages of a 100-byte file. The rest of page 0 reads as zeros;
// touching page 1, which has no file behind it, raises SIGBUS.
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static void on_bus(int sig) {
    (void)sig;
    const char m[] = "SIGBUS: page 1 lies beyond the end of the file\n";
    write(1, m, sizeof m - 1);
    _exit(1);
}

int main(void) {
    long pg = sysconf(_SC_PAGE_SIZE);
    int fd = open("small.bin", O_RDWR | O_CREAT | O_TRUNC, 0644);
    char hundred[100];
    memset(hundred, 'x', sizeof hundred);
    write(fd, hundred, sizeof hundred);

    char *p = mmap(NULL, 2 * pg, PROT_READ, MAP_SHARED, fd, 0);  // mmap itself succeeds
    printf("mmap of %ld bytes over a 100-byte file: %s\n", 2 * pg, p == MAP_FAILED ? "failed" : "ok");
    printf("p[99] = '%c', p[100] = %d, p[%ld] = %d\n", p[99], p[100], pg - 1, p[pg - 1]);
    fflush(stdout);
    signal(SIGBUS, on_bus);
    printf("p[%ld] = %d\n", pg, p[pg]);                          // never printed
    return 0;
}
