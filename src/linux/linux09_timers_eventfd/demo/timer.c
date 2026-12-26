// timer.c: a timer you can read(). First expiry after 50 ms,
// then every 100 ms.
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/timerfd.h>
#include <time.h>
#include <unistd.h>

static double t0;
static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}
static struct timespec ms(long m) {
    return (struct timespec){m / 1000, m % 1000 * 1000000};
}

int main(void) {
    int tfd = timerfd_create(CLOCK_MONOTONIC, TFD_CLOEXEC);
    struct itimerspec s = {.it_value = ms(50),       // first
                           .it_interval = ms(100)};  // then every
    timerfd_settime(tfd, 0, &s, NULL);
    t0 = now_ms();

    for (int i = 0; i < 4; i++) {
        if (i == 3) {
            puts("        ... busy for 350 ms ...");
            usleep(350000);
        }
        uint64_t n;                                  // always 8 bytes
        read(tfd, &n, sizeof n);                     // sleeps until expiry
        printf("%5.0f ms  read: %lu expiration(s)\n", now_ms() - t0, n);
    }

    s = (struct itimerspec){0};                      // all zero: disarm
    timerfd_settime(tfd, 0, &s, NULL);
    fcntl(tfd, F_SETFL, O_NONBLOCK);
    uint64_t n;
    ssize_t r = read(tfd, &n, sizeof n);
    printf("disarmed: read = %zd (%s)\n", r, strerror(errno));
    r = read(tfd, &n, 4);
    printf("4-byte buffer: read = %zd (%s)\n", r, strerror(errno));
    return 0;
}
