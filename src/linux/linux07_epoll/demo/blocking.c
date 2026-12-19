// blocking.c: the problem. Read two pipes in a fixed order with blocking read():
// pipe B has data after 0.1 s, but we sit in read(A) until A gets data at 1 s.
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static void writer(int fd, int delay_ms, const char *msg) {
    if (fork() == 0) {
        usleep(delay_ms * 1000);
        if (write(fd, msg, strlen(msg)) < 0) _exit(1);
        _exit(0);
    }
}

int main(void) {
    int a[2], b[2];
    if (pipe(a) < 0 || pipe(b) < 0) return 1;
    double t0 = ms();
    writer(a[1], 1000, "slow A");
    writer(b[1], 100, "fast B");
    char buf[64];
    ssize_t n = read(a[0], buf, sizeof buf);      // blocks for about 1 s
    printf("%7.1f ms  read A: %.*s\n", ms() - t0, (int)n, buf);
    n = read(b[0], buf, sizeof buf);              // was ready since 0.1 s
    printf("%7.1f ms  read B: %.*s   (it was ready at ~100 ms)\n", ms() - t0, (int)n, buf);
    while (wait(NULL) > 0) {}
    return 0;
}
