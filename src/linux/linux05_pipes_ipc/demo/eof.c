// linux05: parent writes, child reads until EOF.
// ./eof        child closes its copy of the write end: sees EOF, exits.
// ./eof leak   child forgets: read() never returns 0, the child hangs.
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(int argc, char** argv) {
    int leak = argc > 1 && strcmp(argv[1], "leak") == 0;
    int fd[2];
    pipe(fd);
    pid_t pid = fork();
    if (pid == 0) {                       // child: the reader
        if (!leak)
            close(fd[1]);                 // drop our copy of the write end
        char buf[64];
        ssize_t n, total = 0;
        while ((n = read(fd[0], buf, sizeof buf)) > 0) {
            printf("child: read %zd bytes\n", n);
            fflush(stdout);
            total += n;
        }
        printf("child: read returned %zd -> EOF after %zd bytes\n", n, total);
        fflush(stdout);                   // _exit() does not flush stdio
        _exit(0);
    }
    close(fd[0]);                         // parent: the writer
    write(fd[1], "first line\n", 11);
    write(fd[1], "second line\n", 12);
    close(fd[1]);
    printf("parent: wrote 23 bytes and closed its write end\n");
    fflush(stdout);
    int st;
    waitpid(pid, &st, 0);
    printf("parent: child exited\n");
    return 0;
}
