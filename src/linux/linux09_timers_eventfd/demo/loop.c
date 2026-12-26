// loop.c: one epoll loop, three kinds of events. A periodic tick
// (timerfd), results from a worker thread (eventfd), and SIGHUP,
// SIGINT, SIGTERM (signalfd).
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/epoll.h>
#include <sys/eventfd.h>
#include <sys/signalfd.h>
#include <sys/timerfd.h>
#include <time.h>
#include <unistd.h>

static int efd;                              // worker -> loop
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static int queue[64], queued;                // guarded by mu

static double now_ms(void) {
    static double t0;
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    double m = t.tv_sec * 1e3 + t.tv_nsec / 1e6;
    if (t0 == 0)
        t0 = m;
    return m - t0;
}

static void post(int result) {
    pthread_mutex_lock(&mu);
    queue[queued++ % 64] = result;           // 1. the data
    pthread_mutex_unlock(&mu);
    uint64_t one = 1;
    write(efd, &one, sizeof one);            // 2. the wakeup
}

static void *worker(void *arg) {
    (void)arg;
    usleep(130000);
    post(1);                                 // a single result
    usleep(200000);
    post(2);                                 // three in a burst
    post(3);
    post(4);
    return NULL;
}

static void tick_every(int tfd, long ms) {
    struct timespec p = {ms / 1000, ms % 1000 * 1000000};
    struct itimerspec s = {.it_interval = p, .it_value = p};
    timerfd_settime(tfd, 0, &s, NULL);
}

static void watch(int ep, int fd) {
    struct epoll_event ev = {.events = EPOLLIN, .data.fd = fd};
    epoll_ctl(ep, EPOLL_CTL_ADD, fd, &ev);
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    now_ms();
    sigset_t m;
    sigemptyset(&m);
    sigaddset(&m, SIGHUP);
    sigaddset(&m, SIGINT);
    sigaddset(&m, SIGTERM);
    pthread_sigmask(SIG_BLOCK, &m, NULL);    // before any thread

    int sfd = signalfd(-1, &m, SFD_NONBLOCK | SFD_CLOEXEC);
    int tfd = timerfd_create(CLOCK_MONOTONIC, TFD_NONBLOCK | TFD_CLOEXEC);
    efd = eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC);
    int ep = epoll_create1(EPOLL_CLOEXEC);
    watch(ep, sfd);
    watch(ep, tfd);
    watch(ep, efd);
    tick_every(tfd, 100);

    pthread_t th;
    pthread_create(&th, NULL, worker, NULL);

    int running = 1, waits = 0;
    while (running) {
        struct epoll_event ev[8];
        int n = epoll_wait(ep, ev, 8, -1);   // the only place we sleep
        waits++;
        for (int i = 0; i < n; i++) {
            int fd = ev[i].data.fd;
            uint64_t v;
            if (fd == tfd && read(tfd, &v, sizeof v) == sizeof v) {
                printf("%5.0f ms  timer   %lu tick(s)\n", now_ms(), v);
            } else if (fd == efd && read(efd, &v, sizeof v) == sizeof v) {
                pthread_mutex_lock(&mu);
                printf("%5.0f ms  event   counter %lu, %d result(s)\n",
                       now_ms(), v, queued);
                queued = 0;
                pthread_mutex_unlock(&mu);
            } else if (fd == sfd) {
                struct signalfd_siginfo si;
                while (read(sfd, &si, sizeof si) == sizeof si) {
                    printf("%5.0f ms  signal  %u\n", now_ms(), si.ssi_signo);
                    if (si.ssi_signo == SIGHUP)
                        tick_every(tfd, 250);   // "reload": slower tick
                    else
                        running = 0;            // leave the loop
                }
            }
        }
    }
    pthread_join(th, NULL);
    printf("clean exit after %d epoll_wait calls\n", waits);
    close(ep); close(efd); close(tfd); close(sfd);
    return 0;
}
