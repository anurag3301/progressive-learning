// The classic surprise: printf without fflush, then fork.
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    printf("hello from %d\n", getpid());   // stays in the stdio buffer if stdout is a pipe
    if (fork() == 0) return 0;              // child returns from main: exit flushes its copy
    wait(NULL);
    return 0;                               // the parent flushes its copy too
}
