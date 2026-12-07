// linux04: unsafe.c plus one idle thread. Once a second thread exists, glibc's
// malloc really takes the arena lock, and a handler that calls malloc while
// main holds that lock waits for its own thread forever.
#include <pthread.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
#include <unistd.h>

static volatile sig_atomic_t handled;

static void on_alarm(int sig) {
    (void)sig;
    void* q = malloc(5000);                    // NOT async-signal-safe
    free(q);
    handled++;
}

static void* idle(void* arg) {
    (void)arg;
    for (;;) pause();
    return NULL;
}

int main(void) {
    sigset_t all;
    sigfillset(&all);
    pthread_sigmask(SIG_BLOCK, &all, NULL);    // the idle thread inherits this mask
    pthread_t t;
    pthread_create(&t, NULL, idle, NULL);
    pthread_sigmask(SIG_UNBLOCK, &all, NULL);  // main takes the signals

    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_alarm;
    sigaction(SIGALRM, &sa, NULL);
    struct itimerval it = {{0, 50}, {0, 50}};
    setitimer(ITIMER_REAL, &it, NULL);

    for (unsigned long i = 1;; ++i) {
        void* p = malloc(4096 + (i % 64) * 16);
        free(p);
        if (i % 2000000 == 0) {
            printf("%lu allocations, %d signals handled\n", i, (int)handled);
            fflush(stdout);
        }
    }
}
