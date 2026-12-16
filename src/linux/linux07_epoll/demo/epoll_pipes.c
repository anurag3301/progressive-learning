// epoll_pipes.c: one thread serving many pipes. Four writer processes send three
// messages each, at different times; the parent handles whatever is ready, in
// the order it becomes ready, and drops each pipe when its writer is gone.
#include <stdio.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define NPIPES 4
#define NMSG 3
static struct timespec t0;

static double ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (t.tv_sec - t0.tv_sec) * 1e3 + (t.tv_nsec - t0.tv_nsec) / 1e6;
}

static void child(int i, int wfd) {
    for (int k = 0; k < NMSG; k++) {
        // message k of child i is due at (4k + i) * 25 ms: all due times differ
        long due = (4 * k + i) * 25L * 1000000L + 10000000L;
        struct timespec at = {t0.tv_sec + (t0.tv_nsec + due) / 1000000000L,
                              (t0.tv_nsec + due) % 1000000000L};
        clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &at, NULL);
        char msg[32];
        int len = snprintf(msg, sizeof msg, "msg %d from child %d", k, i);
        if (write(wfd, msg, len) != len) _exit(1);
    }
    _exit(0);                       // closing the write end: the reader sees EOF
}

static void show_fdinfo(int ep) {
    char path[64], line[256];
    snprintf(path, sizeof path, "/proc/self/fdinfo/%d", ep);
    FILE *f = fopen(path, "r");
    while (fgets(line, sizeof line, f))
        if (strncmp(line, "tfd:", 4) == 0) printf("  %s", line);
    fclose(f);
}

int main(void) {
    clock_gettime(CLOCK_MONOTONIC, &t0);
    int ep = epoll_create1(EPOLL_CLOEXEC);
    for (int i = 0; i < NPIPES; i++) {
        int p[2];
        if (pipe(p) < 0) return 1;
        if (fork() == 0) {
            close(p[0]);
            child(i, p[1]);
        }
        close(p[1]);                // keep only the read end in the parent
        struct epoll_event ev = {.events = EPOLLIN, .data.fd = p[0]};
        epoll_ctl(ep, EPOLL_CTL_ADD, p[0], &ev);
    }
    printf("epoll fd %d watches (from /proc/self/fdinfo):\n", ep);
    show_fdinfo(ep);

    int open = NPIPES, waits = 0;
    while (open > 0) {
        struct epoll_event evs[8];
        int n = epoll_wait(ep, evs, 8, -1);           // sleep until something is ready
        waits++;
        for (int j = 0; j < n; j++) {
            int fd = evs[j].data.fd;
            char buf[128];
            ssize_t r = read(fd, buf, sizeof buf);
            const char *what = evs[j].events & EPOLLHUP
                ? (evs[j].events & EPOLLIN ? "IN|HUP" : "HUP") : "IN";
            if (r > 0) {
                printf("%6.1f ms  fd %d  %-6s  %.*s\n", ms(), fd, what, (int)r, buf);
            } else {                                  // r == 0: writer closed, EOF
                printf("%6.1f ms  fd %d  %-6s  EOF, removed\n", ms(), fd, what);
                epoll_ctl(ep, EPOLL_CTL_DEL, fd, NULL);
                close(fd);
                open--;
            }
        }
    }
    printf("%d epoll_wait calls, 1 thread, %d pipes\n", waits, NPIPES);
    while (wait(NULL) > 0) {}
    return 0;
}
