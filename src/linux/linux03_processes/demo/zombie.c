// A zombie: the child has exited, the parent has not called wait yet.
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

static void ps(pid_t parent) {
    char cmd[128];
    snprintf(cmd, sizeof cmd, "ps -o pid,ppid,stat,comm --pid %d --ppid %d", parent, parent);
    fflush(stdout);
    system(cmd);
}

int main(void) {
    pid_t pid = fork();
    if (pid == 0) _exit(7);                 // the child exits at once
    sleep(1);                               // the parent is busy, no wait yet
    printf("child %d has exited, the parent has not waited:\n", pid);
    ps(getpid());
    int st;
    waitpid(pid, &st, 0);
    printf("waitpid -> exit code %d. After the wait:\n", WEXITSTATUS(st));
    ps(getpid());
    return 0;
}
