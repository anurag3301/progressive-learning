// event.c: a 64-bit counter in the kernel, behind an fd.
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/eventfd.h>
#include <unistd.h>

static void add(int fd, uint64_t v) {
    ssize_t r = write(fd, &v, sizeof v);
    printf("  write %lu -> %s\n", v, r < 0 ? strerror(errno) : "ok");
}
static void take(int fd) {
    uint64_t v;
    if (read(fd, &v, sizeof v) < 0)
        printf("  read -> %s\n", strerror(errno));
    else
        printf("  read -> %lu\n", v);
}

int main(void) {
    puts("counter mode:");
    int e = eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC);
    add(e, 1);
    add(e, 1);
    add(e, 5);
    take(e);                    // the sum, and back to zero
    take(e);

    puts("semaphore mode:");
    int s = eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC | EFD_SEMAPHORE);
    add(s, 3);
    for (int i = 0; i < 4; i++)
        take(s);                // one at a time

    puts("overflow:");
    add(e, UINT64_MAX - 1);     // the largest value it can hold
    add(e, 1);
    return 0;
}
