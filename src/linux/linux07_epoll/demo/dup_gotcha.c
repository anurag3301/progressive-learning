// dup_gotcha.c: epoll watches the open file description, not just the fd number.
// Closing a registered fd does not remove it while a dup() of it is still open.
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/epoll.h>
#include <unistd.h>

int main(void) {
    int p[2];
    if (pipe(p) < 0) return 1;
    int ep = epoll_create1(0);
    struct epoll_event ev = {.events = EPOLLIN, .data.fd = p[0]};
    epoll_ctl(ep, EPOLL_CTL_ADD, p[0], &ev);

    int copy = dup(p[0]);                   // e.g. a library dup()s it, or we fork
    close(p[0]);                            // "we are done with this fd"
    printf("registered fd %d, dup'ed it to fd %d, closed fd %d\n", p[0], copy, p[0]);

    if (write(p[1], "x", 1) != 1) return 1;
    struct epoll_event out;
    int n = epoll_wait(ep, &out, 1, 100);
    printf("epoll_wait: %d event(s), for fd %d (already closed!)\n", n, out.data.fd);

    int r = epoll_ctl(ep, EPOLL_CTL_DEL, p[0], NULL);
    printf("EPOLL_CTL_DEL fd %d: %d (%s)\n", p[0], r, r ? strerror(errno) : "ok");

    close(copy);                            // last reference gone
    n = epoll_wait(ep, &out, 1, 100);
    printf("after closing fd %d too: %d event(s)\n", copy, n);
    return 0;
}
