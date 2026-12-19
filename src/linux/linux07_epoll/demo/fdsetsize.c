// fdsetsize.c: select() cannot watch fd numbers >= FD_SETSIZE (1024). poll() can.
#include <fcntl.h>
#include <poll.h>
#include <stdio.h>
#include <sys/resource.h>
#include <sys/select.h>
#include <unistd.h>

int main(void) {
    struct rlimit rl;                         // the soft limit is often 1024: raise it
    getrlimit(RLIMIT_NOFILE, &rl);
    if (rl.rlim_cur < 2048 && rl.rlim_max >= 2048) {
        rl.rlim_cur = 2048;
        setrlimit(RLIMIT_NOFILE, &rl);
    }
    int p[2];
    if (pipe(p) < 0 || write(p[1], "x", 1) != 1) return 1;
    int fd = fcntl(p[0], F_DUPFD, 1100);      // a copy of the read end, numbered >= 1100
    printf("FD_SETSIZE = %d, our fd = %d\n", FD_SETSIZE, fd);

    struct pollfd pfd = {.fd = fd, .events = POLLIN};
    int n = poll(&pfd, 1, 0);
    printf("poll() on fd %d: returned %d, POLLIN set: %d\n", fd, n, (pfd.revents & POLLIN) != 0);
    fflush(stdout);

    fd_set set;
    FD_ZERO(&set);
    FD_SET(fd, &set);                         // writes past the end of the 1024-bit set
    printf("not reached when _FORTIFY_SOURCE is on\n");
    return 0;
}
