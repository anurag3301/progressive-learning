// policy.c: what chrt and taskset do, as raw syscalls. Prints our policy, nice,
// affinity and CPU; then tries a real-time policy without privileges.
#define _GNU_SOURCE
#include <errno.h>
#include <sched.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>
#include <unistd.h>

static const char *name(int p) {
    switch (p) {
    case SCHED_OTHER: return "SCHED_OTHER";
    case SCHED_FIFO: return "SCHED_FIFO";
    case SCHED_RR: return "SCHED_RR";
    case SCHED_BATCH: return "SCHED_BATCH";
    case SCHED_IDLE: return "SCHED_IDLE";
    }
    return "?";
}

static void show(const char *when) {
    cpu_set_t s;
    sched_getaffinity(0, sizeof s, &s);
    printf("%-21s %-11s nice %2d  CPUs", when,
           name(sched_getscheduler(0)), getpriority(PRIO_PROCESS, 0));
    for (int c = 0; c < CPU_SETSIZE; c++)
        if (CPU_ISSET(c, &s)) printf(" %d", c);
    printf("  on CPU %d\n", sched_getcpu());
}

int main(void) {
    show("at start:");

    cpu_set_t s;                                   // taskset -c 1
    CPU_ZERO(&s);
    CPU_SET(1, &s);
    sched_setaffinity(0, sizeof s, &s);
    show("after setaffinity(1):");

    struct rlimit rl;
    getrlimit(RLIMIT_RTPRIO, &rl);
    printf("RLIMIT_RTPRIO = %ld\n", (long)rl.rlim_cur);
    struct sched_param p = {.sched_priority = 10}; // chrt -f 10
    if (sched_setscheduler(0, SCHED_FIFO, &p) != 0)
        printf("sched_setscheduler(SCHED_FIFO, 10): %s\n", strerror(errno));

    p.sched_priority = 0;                           // chrt -b 0
    if (sched_setscheduler(0, SCHED_BATCH, &p) == 0) show("after SCHED_BATCH:");
    if (sched_setscheduler(0, SCHED_IDLE, &p) == 0) show("after SCHED_IDLE:");
    if (sched_setscheduler(0, SCHED_OTHER, &p) != 0)
        printf("back to SCHED_OTHER: %s\n", strerror(errno));
    errno = 0;
    if (setpriority(PRIO_PROCESS, 0, getpriority(PRIO_PROCESS, 0) - 1) != 0)
        printf("lower our nice by 1: %s\n", strerror(errno));
    return 0;
}
