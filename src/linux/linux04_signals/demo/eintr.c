// linux04: a signal arrives while read() is blocked. Without SA_RESTART the
// read fails with EINTR; with SA_RESTART the kernel restarts it.
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/time.h>
#include <unistd.h>

static int fds[2];
static volatile sig_atomic_t ticks;

static void on_alarm(int sig) {
    (void)sig;
    int saved = errno;                         // write() may change errno
    if (++ticks == 3)
        write(fds[1], "!", 1);                 // write is async-signal-safe
    errno = saved;
}

static void run(int flags, const char* name) {
    pipe(fds);
    ticks = 0;
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_alarm;
    sa.sa_flags = flags;
    sigaction(SIGALRM, &sa, NULL);
    struct itimerval it = {{0, 200000}, {0, 200000}};    // every 0.2 s
    setitimer(ITIMER_REAL, &it, NULL);

    char c;
    ssize_t n = read(fds[0], &c, 1);           // nothing to read yet: blocks
    int e = errno;
    struct itimerval off = {{0, 0}, {0, 0}};
    setitimer(ITIMER_REAL, &off, NULL);
    if (n < 0)
        printf("%-15s read returned %zd, errno=%s (%s) after %d signal(s)\n",
               name, n, e == EINTR ? "EINTR" : "?", strerror(e), (int)ticks);
    else
        printf("%-15s read returned %zd ('%c') after %d signal(s)\n", name, n, c, (int)ticks);
    close(fds[0]);
    close(fds[1]);
}

int main(void) {
    run(0, "no SA_RESTART:");
    run(SA_RESTART, "SA_RESTART:");
    return 0;
}
