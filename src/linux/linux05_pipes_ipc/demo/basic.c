// linux05: one pipe inside one process. What pipe() returns and what the fds are.
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

int main(void) {
    int fd[2];
    if (pipe(fd) == -1) { perror("pipe"); return 1; }
    printf("pipe() gave read end fd[0]=%d, write end fd[1]=%d\n", fd[0], fd[1]);

    char link[64], path[64];
    for (int i = 0; i < 2; i++) {
        snprintf(path, sizeof path, "/proc/self/fd/%d", fd[i]);
        ssize_t n = readlink(path, link, sizeof link - 1);
        link[n] = '\0';
        printf("%s -> %s\n", path, link);
    }
    struct stat st;
    fstat(fd[0], &st);
    printf("S_ISFIFO(fd[0]) = %d\n", S_ISFIFO(st.st_mode));

    ssize_t w = write(fd[1], "hello", 5);
    printf("write(fd[1], \"hello\", 5) = %zd\n", w);
    char buf[16];
    ssize_t r = read(fd[0], buf, sizeof buf);
    printf("read(fd[0], buf, 16) = %zd: \"%.*s\"\n", r, (int)r, buf);

    // writing to the read end fails: a pipe is one-way
    w = write(fd[0], "x", 1);
    printf("write(fd[0], \"x\", 1) = %zd (%s)\n", w, w < 0 ? strerror(errno) : "ok");
    return 0;
}
