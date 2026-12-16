// lt_et.c: level- vs edge-triggered epoll on one pipe. Write 10 bytes, then
// read at most 4 bytes per wakeup and see which wakeups we get.
#define _GNU_SOURCE                 // for pipe2()
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <sys/epoll.h>
#include <sys/ioctl.h>
#include <unistd.h>

static void run(const char *name, unsigned flags, int drain) {
    int p[2];
    if (pipe2(p, drain ? O_NONBLOCK : 0) < 0) return;
    int ep = epoll_create1(0);
    struct epoll_event ev = {.events = EPOLLIN | flags, .data.fd = p[0]};
    epoll_ctl(ep, EPOLL_CTL_ADD, p[0], &ev);
    if (write(p[1], "0123456789", 10) != 10) return;
    printf("%s\n", name);
    for (int i = 1; i <= 4; i++) {
        struct epoll_event out;
        if (epoll_wait(ep, &out, 1, 100) == 0) {      // 100 ms timeout
            int left;
            ioctl(p[0], FIONREAD, &left);
            printf("  wait %d: timeout, %d bytes still in the pipe\n", i, left);
            break;
        }
        printf("  wait %d: ready, read", i);
        char buf[4];
        ssize_t n;
        do {
            n = read(p[0], buf, sizeof buf);
            if (n > 0) printf(" \"%.*s\"", (int)n, buf);
        } while (drain && n > 0);                     // drain: read until EAGAIN
        if (drain && n < 0 && errno == EAGAIN) printf(" EAGAIN");
        printf("\n");
    }
    close(p[0]);
    close(p[1]);
    close(ep);
}

int main(void) {
    run("level-triggered (default):", 0, 0);
    run("edge-triggered (EPOLLET), one read per wakeup:", EPOLLET, 0);
    run("edge-triggered, non-blocking, read until EAGAIN:", EPOLLET, 1);
    return 0;
}
