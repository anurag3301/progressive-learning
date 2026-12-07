// linux04: blocking, pending, and why standard signals do not queue.
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static volatile sig_atomic_t n_usr1, n_rt;

static void on_sig(int sig) {
    if (sig == SIGUSR1) n_usr1++;
    else n_rt++;
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_sig;
    sigaction(SIGUSR1, &sa, NULL);
    sigaction(SIGRTMIN, &sa, NULL);

    sigset_t block, pending;
    sigemptyset(&block);
    sigaddset(&block, SIGUSR1);
    sigaddset(&block, SIGRTMIN);
    sigprocmask(SIG_BLOCK, &block, NULL);      // nothing gets through now

    for (int i = 0; i < 3; ++i) {
        kill(getpid(), SIGUSR1);
        kill(getpid(), SIGRTMIN);
    }
    sigpending(&pending);
    printf("sent 3 x SIGUSR1 and 3 x SIGRTMIN (%d) while blocked\n", SIGRTMIN);
    printf("pending: SIGUSR1=%d SIGRTMIN=%d, handled so far: %d and %d\n",
           sigismember(&pending, SIGUSR1), sigismember(&pending, SIGRTMIN),
           (int)n_usr1, (int)n_rt);

    sigprocmask(SIG_UNBLOCK, &block, NULL);    // pending signals delivered here
    printf("after unblocking: SIGUSR1 handled %d time(s), SIGRTMIN handled %d time(s)\n",
           (int)n_usr1, (int)n_rt);
    return 0;
}
