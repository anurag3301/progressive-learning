// linux05: how much a pipe holds before write() would block.
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static long fill(int wfd) {              // write 1 byte at a time until EAGAIN
    long total = 0;
    while (write(wfd, "x", 1) == 1)
        total++;
    printf("  write -> %s after %ld bytes\n", strerror(errno), total);
    return total;
}

int main(void) {
    int fd[2];
    pipe2(fd, O_NONBLOCK);
    printf("PIPE_BUF = %d\n", PIPE_BUF);
    printf("F_GETPIPE_SZ = %d\n", fcntl(fd[1], F_GETPIPE_SZ));
    fill(fd[1]);

    char buf[4096];
    ssize_t r = read(fd[0], buf, 1);
    ssize_t w = write(fd[1], "y", 1);
    printf("read %zd byte, then write 1 byte: %zd\n", r, w);
    r = read(fd[0], buf, sizeof buf);
    w = write(fd[1], "z", 1);
    printf("read %zd bytes, then write 1 byte: %zd\n", r, w);

    int p[2];
    pipe2(p, O_NONBLOCK);
    int got = fcntl(p[1], F_SETPIPE_SZ, 1000000);
    printf("F_SETPIPE_SZ(1000000) -> %d\n", got);
    fill(p[1]);
    got = fcntl(p[1], F_SETPIPE_SZ, 2 * 1024 * 1024);
    printf("F_SETPIPE_SZ(2 MiB) -> %d (%s)\n", got, got < 0 ? strerror(errno) : "ok");
    return 0;
}
