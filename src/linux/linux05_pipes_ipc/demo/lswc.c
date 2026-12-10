// linux05: the shell pipeline  ls /etc | wc -l  built by hand.
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    int fd[2];
    if (pipe(fd) == -1) { perror("pipe"); exit(1); }

    pid_t left = fork();
    if (left == 0) {                      // child 1: ls, stdout -> pipe
        dup2(fd[1], STDOUT_FILENO);
        close(fd[0]);
        close(fd[1]);
        execlp("ls", "ls", "/etc", (char*)NULL);
        perror("execlp ls");
        _exit(127);
    }

    pid_t right = fork();
    if (right == 0) {                     // child 2: wc, stdin <- pipe
        dup2(fd[0], STDIN_FILENO);
        close(fd[0]);
        close(fd[1]);
        execlp("wc", "wc", "-l", (char*)NULL);
        perror("execlp wc");
        _exit(127);
    }

    close(fd[0]);                         // the parent must close both ends,
    close(fd[1]);                         // or wc never sees EOF
    int st;
    waitpid(left, &st, 0);
    printf("ls exited with %d\n", WEXITSTATUS(st));
    waitpid(right, &st, 0);
    printf("wc exited with %d\n", WEXITSTATUS(st));
    return 0;
}
