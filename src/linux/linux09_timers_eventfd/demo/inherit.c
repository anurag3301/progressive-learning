// inherit.c: a blocked signal stays blocked across fork and exec.
// Start "sleep 1", send it SIGTERM after 100 ms, see when it dies.
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static void run(const char *name, int reset) {
    double t0 = now_ms();
    pid_t pid = fork();
    if (pid == 0) {
        if (reset) {                        // the fix
            sigset_t none;
            sigemptyset(&none);
            sigprocmask(SIG_SETMASK, &none, NULL);
        }
        execlp("sleep", "sleep", "1", (char *)NULL);
        _exit(127);
    }
    usleep(100000);
    kill(pid, SIGTERM);
    int st;
    waitpid(pid, &st, 0);
    printf("%-16s child gone after %4.0f ms: ", name, now_ms() - t0);
    if (WIFSIGNALED(st))
        printf("killed by %s\n", strsignal(WTERMSIG(st)));
    else
        printf("exit status %d\n", WEXITSTATUS(st));
}

int main(void) {
    sigset_t m;
    sigemptyset(&m);
    sigaddset(&m, SIGTERM);
    sigprocmask(SIG_BLOCK, &m, NULL);       // as for signalfd
    run("mask inherited:", 0);
    run("mask reset:", 1);
    return 0;
}
