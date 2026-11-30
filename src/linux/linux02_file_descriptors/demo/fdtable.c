// fdtable.c: an fd is the lowest free index in this process's fd table.
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void) {
    int a = open("a.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int b = open("b.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    printf("a.txt -> fd %d, b.txt -> fd %d\n", a, b);
    close(a);
    int c = open("c.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    printf("closed %d, c.txt -> fd %d (the lowest free slot)\n", a, c);
    fflush(stdout);
    char cmd[160];
    snprintf(cmd, sizeof cmd, "ls -l /proc/%d/fd | awk 'NR>1{print $9,$10,$11}' | sed 's|/.*/demo/|./|'", (int)getpid());
    return system(cmd);
}
