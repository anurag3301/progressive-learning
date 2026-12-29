// linux11: the same idea with fork. The child changes its own copy.
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int shared = 0;

int main(void) {
    if (fork() == 0) {
        shared = 42;
        _exit(0);
    }
    wait(NULL);
    printf("parent: shared is now %d\n", shared);
}
