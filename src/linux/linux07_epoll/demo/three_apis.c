// three_apis.c: the same question asked three ways. Three pipes, two of them
// have data: which read ends are readable right now? (timeout 0 = just look)
#include <poll.h>
#include <stdio.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/select.h>
#include <unistd.h>

#define N 3
static int rd[N];

static void with_select(void) {
    fd_set set;
    FD_ZERO(&set);                       // rebuilt before every call
    int maxfd = -1;
    for (int i = 0; i < N; i++) {
        FD_SET(rd[i], &set);
        if (rd[i] > maxfd) maxfd = rd[i];
    }
    struct timeval tv = {0, 0};
    int n = select(maxfd + 1, &set, NULL, NULL, &tv);   // kernel overwrites set
    printf("select: %d ready:", n);
    for (int i = 0; i < N; i++)          // scan every fd to find the ready ones
        if (FD_ISSET(rd[i], &set)) printf(" fd %d", rd[i]);
    printf("\n");
}

static void with_poll(void) {
    struct pollfd p[N];
    for (int i = 0; i < N; i++)
        p[i] = (struct pollfd){.fd = rd[i], .events = POLLIN};
    int n = poll(p, N, 0);               // kernel fills in p[i].revents
    printf("poll:   %d ready:", n);
    for (int i = 0; i < N; i++)
        if (p[i].revents & POLLIN) printf(" fd %d", p[i].fd);
    printf("\n");
}

static void with_epoll(void) {
    int ep = epoll_create1(EPOLL_CLOEXEC);
    for (int i = 0; i < N; i++) {        // register once
        struct epoll_event ev = {.events = EPOLLIN, .data.fd = rd[i]};
        epoll_ctl(ep, EPOLL_CTL_ADD, rd[i], &ev);
    }
    struct epoll_event out[N];
    int n = epoll_wait(ep, out, N, 0);   // returns only the ready ones
    printf("epoll:  %d ready:", n);
    for (int i = 0; i < n; i++) printf(" fd %d", out[i].data.fd);
    printf("\n");
    close(ep);
}

int main(void) {
    for (int i = 0; i < N; i++) {
        int p[2];
        if (pipe(p) < 0) return 1;
        rd[i] = p[0];
        if (i > 0 && write(p[1], "x", 1) != 1) return 1;  // pipes 1, 2 get a byte
    }
    with_select();
    with_poll();
    with_epoll();
    return 0;
}
