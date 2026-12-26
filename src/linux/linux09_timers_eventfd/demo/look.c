// look.c: the three fds as /proc shows them.
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/eventfd.h>
#include <sys/signalfd.h>
#include <sys/timerfd.h>
#include <unistd.h>

static void show(int fd) {
    char path[64], buf[256];
    snprintf(path, sizeof path, "/proc/self/fd/%d", fd);
    ssize_t n = readlink(path, buf, sizeof buf - 1);
    buf[n > 0 ? n : 0] = 0;
    printf("fd %d -> %s\n", fd, buf);
    snprintf(path, sizeof path, "/proc/self/fdinfo/%d", fd);
    FILE *f = fopen(path, "r");
    while (f && fgets(buf, sizeof buf, f))
        if (!strstr(buf, "pos:") && !strstr(buf, "flags:")
            && !strstr(buf, "mnt_id:") && !strstr(buf, "ino:"))
            printf("     %s", buf);
    if (f)
        fclose(f);
}

int main(void) {
    int t = timerfd_create(CLOCK_MONOTONIC, 0);
    struct itimerspec s = {.it_interval.tv_nsec = 100000000,
                           .it_value.tv_nsec = 100000000};
    timerfd_settime(t, 0, &s, NULL);
    usleep(250000);                 // two periods pass, unread
    int e = eventfd(7, 0);
    sigset_t m;
    sigemptyset(&m);
    sigaddset(&m, SIGTERM);         // 15 -> bit 14 -> 0x4000
    int g = signalfd(-1, &m, 0);
    show(t);
    show(e);
    show(g);
    return 0;
}
