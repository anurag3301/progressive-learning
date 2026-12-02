// Orphans: the parent exits first. Who becomes the new parent?
// Plain run, then "sub": the grandparent marks itself a child subreaper.
#include <stdio.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <unistd.h>

static void comm_of(pid_t p, char* out, size_t n) {
    char path[64];
    snprintf(path, sizeof path, "/proc/%d/comm", p);
    FILE* f = fopen(path, "r");
    snprintf(out, n, "?");
    if (f) { fscanf(f, "%63s", out); fclose(f); }
}

int main(int argc, char** argv) {
    if (argc > 1 && strcmp(argv[1], "sub") == 0)
        prctl(PR_SET_CHILD_SUBREAPER, 1);
    printf("grandparent: pid=%d\n", getpid());
    fflush(stdout);
    if (fork() == 0) {                          // the middle process
        pid_t mid = getpid();
        if (fork() == 0) {                      // the grandchild
            printf("grandchild : ppid=%d (the middle process)\n", getppid());
            fflush(stdout);
            sleep(1);                           // the middle exits meanwhile
            char comm[64];
            pid_t p = getppid();
            comm_of(p, comm, sizeof comm);
            printf("grandchild : %d is gone, ppid=%d (%s)\n", mid, p, comm);
            fflush(stdout);
            _exit(0);
        }
        usleep(300000);                         // let the grandchild print first
        _exit(0);                               // the middle exits without waiting
    }
    wait(NULL);                                 // reap the middle
    sleep(2);
    printf("grandparent: waitpid(-1, WNOHANG) -> %d\n", waitpid(-1, NULL, WNOHANG));
    return 0;
}
