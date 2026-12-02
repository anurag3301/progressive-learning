// fork basics: one call, two returns. And the child's memory is a copy (x).
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

int x = 10;

int main(void) {
    printf("before fork: pid=%d\n", getpid());
    fflush(stdout);                      // empty the stdio buffer before fork

    pid_t pid = fork();
    if (pid < 0) { perror("fork"); return 1; }
    if (pid == 0) {                      // child
        x += 1;
        printf("child : fork returned %d, pid=%d ppid=%d, x=%d at %p\n",
               pid, getpid(), getppid(), x, (void*)&x);
        exit(0);
    }
    waitpid(pid, NULL, 0);               // parent
    printf("parent: fork returned %d, pid=%d, x=%d at %p\n",
           pid, getpid(), x, (void*)&x);
    return 0;
}
