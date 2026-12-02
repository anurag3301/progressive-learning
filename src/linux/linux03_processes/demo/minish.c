// minish: a tiny shell. Read a line, split it on spaces,
// fork, exec the command in the child, wait in the parent.
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    char line[1024];
    for (;;) {
        printf("minish$ ");
        fflush(stdout);
        if (!fgets(line, sizeof line, stdin)) break;          // end of input

        char* argv[64];
        int argc = 0;
        for (char* w = strtok(line, " \t\n"); w && argc < 63; w = strtok(NULL, " \t\n"))
            argv[argc++] = w;
        argv[argc] = NULL;
        if (argc == 0) continue;
        if (strcmp(argv[0], "exit") == 0) break;              // a builtin

        pid_t pid = fork();
        if (pid < 0) { perror("fork"); continue; }
        if (pid == 0) {                                       // child
            execvp(argv[0], argv);
            fprintf(stderr, "minish: %s: %s\n", argv[0], strerror(errno));
            _exit(127);                                       // exec failed
        }
        int st;                                               // parent
        while (waitpid(pid, &st, 0) < 0 && errno == EINTR) {}
        if (WIFEXITED(st))
            printf("[pid %d exited with %d]\n", pid, WEXITSTATUS(st));
        else if (WIFSIGNALED(st))
            printf("[pid %d killed by signal %d]\n", pid, WTERMSIG(st));
    }
    printf("\n");
    return 0;
}
