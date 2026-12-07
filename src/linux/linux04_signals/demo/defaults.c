// linux04: what the default action does. Three children die three ways;
// the parent decodes each wait status.
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

static void report(const char* what, pid_t pid) {
    int st;
    waitpid(pid, &st, 0);
    if (WIFSIGNALED(st))
        printf("%-26s killed by signal %2d (%s)%s\n", what, WTERMSIG(st),
               sigabbrev_np(WTERMSIG(st)), WCOREDUMP(st) ? ", core dumped" : "");
    else
        printf("%-26s exited with %d\n", what, WEXITSTATUS(st));
}

int main(void) {
    struct rlimit no_core = {0, 0};
    setrlimit(RLIMIT_CORE, &no_core);          // keep the demo directory clean

    pid_t a = fork();
    if (a == 0) { pause(); _exit(0); }         // waits forever
    usleep(100000);
    kill(a, SIGTERM);
    report("child 1: SIGTERM", a);

    pid_t b = fork();
    if (b == 0) { volatile int* p = NULL; *p = 1; _exit(0); }
    report("child 2: *NULL = 1", b);

    int fd[2];
    pipe(fd);
    pid_t c = fork();
    if (c == 0) { close(fd[0]); write(fd[1], "x", 1); _exit(0); }
    close(fd[0]);
    close(fd[1]);
    report("child 3: write, no reader", c);
    return 0;
}
