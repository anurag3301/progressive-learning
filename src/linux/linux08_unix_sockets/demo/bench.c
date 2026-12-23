// bench.c: ping-pong latency and bulk throughput, AF_UNIX
// socketpair vs TCP over 127.0.0.1. Timings vary between runs.
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

enum { ROUNDS = 50000, CHUNK = 65536, TOTAL_MB = 256 };

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

static void xwrite(int fd, const void *p, size_t n) {
    if (write(fd, p, n) != (ssize_t)n) {
        perror("write");
        exit(1);
    }
}

static void tcp_pair(int sv[2]) {         // a connected TCP pair
    int l = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    struct sockaddr_in a = {.sin_family = AF_INET,
                            .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t len = sizeof a;
    bind(l, (struct sockaddr *)&a, len);  // port 0: any free port
    listen(l, 1);
    getsockname(l, (struct sockaddr *)&a, &len);
    sv[0] = socket(AF_INET, SOCK_STREAM, 0);
    connect(sv[0], (struct sockaddr *)&a, len);
    sv[1] = accept(l, NULL, NULL);
    for (int i = 0; i < 2; i++)
        setsockopt(sv[i], IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
    close(l);
}

static void run(const char *name, int sv[2]) {
    static char buf[CHUNK];
    fflush(stdout);                       // before fork
    pid_t pid = fork();
    if (pid == 0) {                       // child: echo, then sink
        close(sv[0]);
        for (int i = 0; i < ROUNDS; i++)
            if (read(sv[1], buf, 1) == 1)
                xwrite(sv[1], buf, 1);
        while (read(sv[1], buf, CHUNK) > 0) {}
        _exit(0);                         // no stdio flush
    }
    close(sv[1]);
    double t0 = now();
    for (int i = 0; i < ROUNDS; i++) {
        xwrite(sv[0], "x", 1);
        if (read(sv[0], buf, 1) != 1)
            exit(1);
    }
    double t1 = now();
    for (long sent = 0; sent < TOTAL_MB * 1048576L; sent += CHUNK)
        xwrite(sv[0], buf, CHUNK);
    close(sv[0]);
    waitpid(pid, NULL, 0);
    double t2 = now();
    printf("%-12s round trip %5.1f us   bulk %5.0f MB/s\n", name,
           (t1 - t0) / ROUNDS * 1e6, TOTAL_MB / (t2 - t1));
}

int main(void) {
    int sv[2];
    socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
    run("AF_UNIX", sv);
    tcp_pair(sv);
    run("TCP loopback", sv);
    return 0;
}
