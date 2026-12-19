// scale.c: the cost of one "what is ready?" call when N pipes are watched and
// only one of them has data. poll() scans all N every call; epoll_wait() does not.
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/epoll.h>
#include <sys/resource.h>
#include <time.h>
#include <unistd.h>

#define CALLS 2000

static double now_us(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e6 + t.tv_nsec / 1e3;
}

int main(void) {
    struct rlimit rl;                         // 10000 pipes need 20000 fds
    getrlimit(RLIMIT_NOFILE, &rl);
    if (rl.rlim_cur < 25000 && rl.rlim_max >= 25000) {
        rl.rlim_cur = 25000;
        setrlimit(RLIMIT_NOFILE, &rl);
    }
    printf("%6s  %14s  %16s  %14s\n", "N", "poll us/call", "epoll_wait us/call", "epoll_ctl ADD us");
    for (int N = 10; N <= 10000; N *= 10) {
        int *rd = malloc(N * sizeof *rd), *wr = malloc(N * sizeof *wr);
        for (int i = 0; i < N; i++) {
            int p[2];
            if (pipe(p) < 0) { perror("pipe"); return 1; }
            rd[i] = p[0];
            wr[i] = p[1];
        }
        if (write(wr[N - 1], "x", 1) != 1) return 1;   // only the last pipe is readable

        struct pollfd *pf = malloc(N * sizeof *pf);
        for (int i = 0; i < N; i++) pf[i] = (struct pollfd){.fd = rd[i], .events = POLLIN};
        double t = now_us();
        for (int c = 0; c < CALLS; c++) poll(pf, N, 0);
        double poll_us = (now_us() - t) / CALLS;

        int ep = epoll_create1(0);
        t = now_us();
        for (int i = 0; i < N; i++) {
            struct epoll_event ev = {.events = EPOLLIN, .data.fd = rd[i]};
            epoll_ctl(ep, EPOLL_CTL_ADD, rd[i], &ev);
        }
        double add_us = now_us() - t;
        struct epoll_event out[16];
        t = now_us();
        for (int c = 0; c < CALLS; c++) epoll_wait(ep, out, 16, 0);
        double ep_us = (now_us() - t) / CALLS;

        printf("%6d  %14.2f  %18.2f  %16.0f\n", N, poll_us, ep_us, add_us);
        close(ep);
        for (int i = 0; i < N; i++) { close(rd[i]); close(wr[i]); }
        free(rd); free(wr); free(pf);
    }
    return 0;
}
