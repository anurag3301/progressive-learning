// Decoding the wait status: a normal exit, or killed by a signal.
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static void report(const char* what, pid_t pid) {
    int st;
    waitpid(pid, &st, 0);
    if (WIFEXITED(st))
        printf("%-10s status 0x%04x: exited, code %d\n", what, st, WEXITSTATUS(st));
    else if (WIFSIGNALED(st))
        printf("%-10s status 0x%04x: signal %d (%s)\n", what, st, WTERMSIG(st),
               strsignal(WTERMSIG(st)));
    fflush(stdout);                             // or the next fork copies the buffer
}

int main(void) {
    pid_t a = fork();
    if (a == 0) exit(3);
    report("exit(3)", a);

    pid_t b = fork();
    if (b == 0) exit(258);                      // only the low 8 bits survive
    report("exit(258)", b);

    pid_t c = fork();
    if (c == 0) { volatile int* p = NULL; return *p; }   // segfault
    report("NULL read", c);

    pid_t d = fork();
    if (d == 0) pause();
    kill(d, SIGKILL);
    report("SIGKILL", d);
    return 0;
}
