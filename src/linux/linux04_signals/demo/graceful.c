// linux04: the same worker, shut down cleanly. SIGTERM and SIGINT are blocked
// and read from a signalfd, so they arrive as data in the main loop, never
// in the middle of other code. On a signal: finish the current record, flush,
// remove the pid file, exit 0.
#define _GNU_SOURCE
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/signalfd.h>
#include <unistd.h>

int main(void) {
    sigset_t mask;
    sigemptyset(&mask);
    sigaddset(&mask, SIGTERM);
    sigaddset(&mask, SIGINT);
    sigprocmask(SIG_BLOCK, &mask, NULL);       // 1. no default action any more
    int sfd = signalfd(-1, &mask, SFD_CLOEXEC); // 2. signals become readable

    FILE* pidf = fopen("graceful.pid", "w");
    fprintf(pidf, "%d\n", getpid());
    fclose(pidf);

    FILE* log = fopen("graceful.log", "w");
    int i = 0;
    for (;;) {
        fprintf(log, "record %d\n", ++i);
        struct pollfd p = {sfd, POLLIN, 0};
        if (poll(&p, 1, 100) == 1) {           // 3. tick every 100 ms, or a signal
            struct signalfd_siginfo si;
            read(sfd, &si, sizeof si);
            fprintf(log, "got %s from pid %u after %d records: shutting down\n",
                    sigabbrev_np(si.ssi_signo), si.ssi_pid, i);
            break;
        }
    }
    fclose(log);                               // 4. flush everything
    unlink("graceful.pid");                    // 5. clean up
    printf("sizeof(struct signalfd_siginfo) = %zu\n", sizeof(struct signalfd_siginfo));
    return 0;                                  // 6. exit status 0
}
