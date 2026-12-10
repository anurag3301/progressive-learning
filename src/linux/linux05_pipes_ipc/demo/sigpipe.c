// linux05: writing to a pipe whose read end is closed.
// ./sigpipe         default action: SIGPIPE kills us
// ./sigpipe ignore  SIGPIPE ignored: write() fails with EPIPE instead
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char** argv) {
    if (argc > 1 && strcmp(argv[1], "ignore") == 0)
        signal(SIGPIPE, SIG_IGN);
    int fd[2];
    pipe(fd);
    close(fd[0]);                         // no reader left
    fprintf(stderr, "writing to a pipe with no reader...\n");
    ssize_t n = write(fd[1], "x", 1);
    fprintf(stderr, "write returned %zd, errno %d (%s)\n", n, errno, strerror(errno));
    return 0;
}
