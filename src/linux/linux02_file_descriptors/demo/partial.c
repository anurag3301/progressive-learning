// partial.c: read and write may transfer fewer bytes than you asked for.
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

// keep calling write() until everything is written (or a real error)
static ssize_t write_all(int fd, const char* p, size_t len) {
    size_t done = 0;
    while (done < len) {
        ssize_t n = write(fd, p + done, len - done);
        if (n < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        done += (size_t)n;
    }
    return (ssize_t)done;
}

static char big[100000];

int main(void) {
    int p[2];
    pipe(p);

    // a short read: 10 bytes are in the pipe, we ask for 4096
    write(p[1], "0123456789", 10);
    char buf[4096];
    ssize_t n = read(p[0], buf, sizeof buf);
    printf("read(4096) from a pipe holding 10 bytes -> %zd\n", n);

    // a short write: a non-blocking pipe holds 64 KiB by default
    printf("pipe capacity (F_GETPIPE_SZ): %d\n", fcntl(p[1], F_GETPIPE_SZ));
    fcntl(p[1], F_SETFL, fcntl(p[1], F_GETFL) | O_NONBLOCK);
    memset(big, 'x', sizeof big);
    n = write(p[1], big, sizeof big);
    printf("write(100000) to an empty non-blocking pipe -> %zd\n", n);
    n = write(p[1], big, sizeof big);
    printf("write again while it is full -> %zd, errno=%d (%s)\n", n, errno, strerror(errno));

    // write_all() with a reader: blocking again, loop until all is written
    fcntl(p[1], F_SETFL, fcntl(p[1], F_GETFL) & ~O_NONBLOCK);
    int q[2];
    pipe(q);
    fflush(stdout);                          // else the child inherits our buffered output
    if (fork() == 0) {                       // child: read until EOF
        close(q[1]);
        long total = 0;
        while ((n = read(q[0], buf, sizeof buf)) > 0) total += n;
        printf("reader got %ld bytes in total\n", total);
        return 0;
    }
    close(q[0]);
    n = write_all(q[1], big, sizeof big);
    printf("write_all(100000) -> %zd\n", n);
    close(q[1]);
    return 0;
}
