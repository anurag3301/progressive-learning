// sig.c: signals as data. "./sig" blocks them first, as it should.
// "./sig noblock" forgets to.
#include <signal.h>
#include <stdio.h>
#include <sys/signalfd.h>
#include <unistd.h>

int main(int argc, char **argv) {
    (void)argv;
    setvbuf(stdout, NULL, _IOLBF, 0);
    sigset_t m;
    sigemptyset(&m);
    sigaddset(&m, SIGTERM);
    sigaddset(&m, SIGUSR1);
    sigaddset(&m, SIGRTMIN);
    if (argc == 1)
        sigprocmask(SIG_BLOCK, &m, NULL);   // no default action
    int sfd = signalfd(-1, &m, SFD_NONBLOCK | SFD_CLOEXEC);

    puts("raising SIGUSR1 x3, SIGRTMIN x3, SIGTERM x1");
    for (int i = 0; i < 3; i++) {
        kill(getpid(), SIGUSR1);
        kill(getpid(), SIGRTMIN);
    }
    kill(getpid(), SIGTERM);

    struct signalfd_siginfo si[8];          // read many at once
    ssize_t n = read(sfd, si, sizeof si);
    printf("one read: %zd bytes = %zd signals\n", n, n / (ssize_t)sizeof si[0]);
    for (int i = 0; i < n / (ssize_t)sizeof si[0]; i++)
        printf("  signal %2u from pid %s, uid %u\n", si[i].ssi_signo,
               si[i].ssi_pid == (unsigned)getpid() ? "self" : "other",
               si[i].ssi_uid);
    return 0;
}
