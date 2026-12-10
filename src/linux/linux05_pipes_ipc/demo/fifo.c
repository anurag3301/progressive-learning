// linux05: opening a FIFO. open() waits for the other side.
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

int main(void) {
    unlink("myfifo");
    mkfifo("myfifo", 0600);

    // non-blocking open for writing with no reader: fails at once
    int w = open("myfifo", O_WRONLY | O_NONBLOCK);
    printf("open(O_WRONLY|O_NONBLOCK), no reader: %d (%s)\n", w, strerror(errno));

    if (fork() == 0) {                    // the writer arrives one second later
        sleep(1);
        int fd = open("myfifo", O_WRONLY);
        write(fd, "hello through a FIFO\n", 21);
        _exit(0);
    }
    double t0 = now();
    int r = open("myfifo", O_RDONLY);     // blocks until a writer opens
    printf("open(O_RDONLY) returned fd %d after %.2f s\n", r, now() - t0);
    char buf[64];
    ssize_t n = read(r, buf, sizeof buf);
    printf("read %zd bytes: %.*s", n, (int)n, buf);
    n = read(r, buf, sizeof buf);
    printf("read again: %zd (the writer exited: EOF)\n", n);
    unlink("myfifo");
    return 0;
}
