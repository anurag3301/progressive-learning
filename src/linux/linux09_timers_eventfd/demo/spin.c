// spin.c: what if the loop never read()s the timerfd? Count how
// often epoll_wait returns in the 100 ms after a single expiry.
#include <stdint.h>
#include <stdio.h>
#include <sys/epoll.h>
#include <sys/timerfd.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static void run(const char *name, uint32_t events, int do_read) {
    int tfd = timerfd_create(CLOCK_MONOTONIC, TFD_NONBLOCK);
    struct itimerspec s = {.it_value.tv_nsec = 10 * 1000000};  // once
    timerfd_settime(tfd, 0, &s, NULL);
    int ep = epoll_create1(0);
    struct epoll_event ev = {.events = events};
    epoll_ctl(ep, EPOLL_CTL_ADD, tfd, &ev);

    long wakeups = 0;
    double end = now_ms() + 110;
    while (now_ms() < end) {
        if (epoll_wait(ep, &ev, 1, 20) == 1) {
            wakeups++;
            uint64_t n;
            if (do_read)
                read(tfd, &n, sizeof n);
        }
    }
    printf("%-28s %6ld wakeup(s)\n", name, wakeups);
    close(ep);
    close(tfd);
}

int main(void) {
    run("level, with read", EPOLLIN, 1);
    run("level, read forgotten", EPOLLIN, 0);
    run("edge, read forgotten", EPOLLIN | EPOLLET, 0);
    return 0;
}
