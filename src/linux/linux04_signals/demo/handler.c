// linux04: a handler installed with sigaction and SA_SIGINFO. The handler only
// stores what it was told; main prints it (printf is not async-signal-safe).
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static volatile sig_atomic_t got_sig, got_pid;

static void on_signal(int sig, siginfo_t* si, void* ctx) {
    (void)ctx;
    got_sig = sig;
    got_pid = si->si_pid;
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_sigaction = on_signal;
    sa.sa_flags = SA_SIGINFO;
    sigemptyset(&sa.sa_mask);
    sigaction(SIGUSR1, &sa, NULL);

    printf("my pid is %d, sending myself SIGUSR1\n", getpid());
    fflush(stdout);
    kill(getpid(), SIGUSR1);
    printf("back in main: handler saw signal %d (%s) from pid %d\n",
           (int)got_sig, sigabbrev_np(got_sig), (int)got_pid);
    return 0;
}
