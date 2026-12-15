// nodelay.c: a client sends each request as two small writes (a 10-byte header,
// then a 10-byte body) and waits for a 1-byte reply. Over loopback, on one host.
// usage: ./nodelay nagle|nodelay|writev [rounds]
//   nagle    default socket: Nagle's algorithm is on
//   nodelay  setsockopt(TCP_NODELAY, 1) on the client
//   writev   Nagle on, but header and body leave in one writev() call
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/uio.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double now_us(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e6 + t.tv_nsec / 1e3;
}

static void read_full(int fd, char *buf, size_t n) {
    while (n) {
        ssize_t r = read(fd, buf, n);
        if (r <= 0) { perror("read"); exit(1); }
        buf += r;
        n -= r;
    }
}

int main(int argc, char **argv) {
    const char *mode = argc > 1 ? argv[1] : "nagle";
    int rounds = argc > 2 ? atoi(argv[2]) : 20;

    int ls = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t al = sizeof a;
    bind(ls, (struct sockaddr *)&a, al);          // port 0: the kernel picks one
    listen(ls, 1);
    getsockname(ls, (struct sockaddr *)&a, &al);

    if (fork() == 0) {                             // server: read 20 bytes, reply 1
        int c = accept(ls, NULL, NULL);
        char req[20];
        for (int i = 0; i < rounds; i++) {
            read_full(c, req, sizeof req);
            if (write(c, "k", 1) != 1) _exit(1);
        }
        _exit(0);
    }

    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (strcmp(mode, "nodelay") == 0) {
        int one = 1;
        setsockopt(s, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
    }
    connect(s, (struct sockaddr *)&a, al);

    char hdr[10] = "HEADER...", body[10] = "BODY.....", rep;
    double total = 0, worst = 0;
    for (int i = 0; i < rounds; i++) {
        double t0 = now_us();
        if (strcmp(mode, "writev") == 0) {
            struct iovec v[2] = {{hdr, 10}, {body, 10}};
            if (writev(s, v, 2) != 20) return 1;
        } else {
            if (write(s, hdr, 10) != 10) return 1;    // two small writes
            if (write(s, body, 10) != 10) return 1;
        }
        read_full(s, &rep, 1);
        double dt = now_us() - t0;
        total += dt;
        if (dt > worst) worst = dt;
        if (i < 4 || i == rounds - 1)
            printf("  round %2d: %8.1f us\n", i, dt);
    }
    printf("%-8s %d rounds: average %.1f us, worst %.1f us\n", mode, rounds, total / rounds, worst);
    close(s);
    wait(NULL);
    return 0;
}
