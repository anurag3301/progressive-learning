// bench.c: the cost of a wakeup, eventfd vs pipe.
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/eventfd.h>
#include <time.h>
#include <unistd.h>

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

struct chan { int r, w; };                 // read end, write end
struct pair { struct chan a, b; int n; };

static void sig(int fd) { uint64_t v = 1; write(fd, &v, sizeof v); }
static void wait1(int fd) { uint64_t v; read(fd, &v, sizeof v); }

static void *echo(void *p) {
    struct pair *x = p;
    for (int i = 0; i < x->n; i++) {
        wait1(x->a.r);
        sig(x->b.w);
    }
    return NULL;
}

static void run(const char *name, struct chan a, struct chan b) {
    enum { N = 1000000, M = 50000 };
    double t0 = now_ns();
    for (int i = 0; i < N; i++) {          // no sleeping involved
        sig(a.w);
        wait1(a.r);
    }
    double t1 = now_ns();
    struct pair x = {a, b, M};
    pthread_t th;
    pthread_create(&th, NULL, echo, &x);
    double t2 = now_ns();
    for (int i = 0; i < M; i++) {          // wake a thread, and back
        sig(a.w);
        wait1(b.r);
    }
    double t3 = now_ns();
    pthread_join(th, NULL);
    printf("%-8s write+read %5.0f ns   thread round trip %5.1f us\n",
           name, (t1 - t0) / N, (t3 - t2) / M / 1000);
}

int main(void) {
    int e1 = eventfd(0, 0), e2 = eventfd(0, 0), p1[2], p2[2];
    if (pipe(p1) || pipe(p2))
        return 1;
    run("eventfd", (struct chan){e1, e1}, (struct chan){e2, e2});
    run("pipe", (struct chan){p1[0], p1[1]}, (struct chan){p2[0], p2[1]});
    return 0;
}
