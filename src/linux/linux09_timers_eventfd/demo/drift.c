// drift.c: do 5 ms of work every 50 ms, 20 times. Once with
// nanosleep after the work, once with a periodic timerfd.
#include <stdint.h>
#include <stdio.h>
#include <sys/timerfd.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}
static void work(void) {
    double end = now_ms() + 5;
    while (now_ms() < end) {}
}

int main(void) {
    struct timespec p = {0, 50 * 1000000};
    double t0 = now_ms();
    for (int i = 0; i < 20; i++) {
        nanosleep(&p, NULL);
        work();
    }
    double a = now_ms() - t0;

    int tfd = timerfd_create(CLOCK_MONOTONIC, 0);
    struct itimerspec s = {p, p};
    timerfd_settime(tfd, 0, &s, NULL);
    t0 = now_ms();
    for (int i = 0; i < 20; i++) {
        uint64_t n;
        read(tfd, &n, sizeof n);
        work();
    }
    double b = now_ms() - t0;
    printf("20 periods of 50 ms, 5 ms of work in each\n");
    printf("nanosleep loop: %6.1f ms\n", a);
    printf("timerfd loop:   %6.1f ms\n", b);
    return 0;
}
