// linux04: why malloc in a signal handler is wrong. main allocates in a loop,
// a timer interrupts it thousands of times a second, and the handler
// allocates too. If the signal lands while main holds malloc's arena lock,
// the handler waits for a lock its own thread holds: deadlock.
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>

static volatile sig_atomic_t handled;

static void on_alarm(int sig) {
    (void)sig;
    void* q = malloc(5000);                    // NOT async-signal-safe
    free(q);
    handled++;
}

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_alarm;
    sigaction(SIGALRM, &sa, NULL);
    struct itimerval it = {{0, 50}, {0, 50}};  // as often as the kernel allows
    setitimer(ITIMER_REAL, &it, NULL);

    for (unsigned long i = 1;; ++i) {
        void* p = malloc(4096 + (i % 64) * 16); // above the tcache limit: takes the lock
        free(p);
        if (i % 2000000 == 0) {
            printf("%lu allocations, %d signals handled\n", i, (int)handled);
            fflush(stdout);
        }
    }
}
