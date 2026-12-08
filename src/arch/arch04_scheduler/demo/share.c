// share.c: CPU-bound children pinned to ONE CPU, each with its own nice offset
// (or SCHED_IDLE / SCHED_BATCH). Run for a few seconds, then report how much CPU
// each got, next to the share predicted by the kernel's nice-to-weight table.
// usage: ./share SECONDS spec...   spec = +N (nice offset), idle, batch
#define _GNU_SOURCE
#include <sched.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

// kernel/sched/core.c: sched_prio_to_weight[40], index = nice + 20
static const int weight[40] = {
    88761, 71755, 56483, 46273, 36291, 29154, 23254, 18705, 14949, 11916,
     9548,  7620,  6100,  4904,  3906,  3121,  2501,  1991,  1586,  1277,
     1024,   820,   655,   526,   423,   335,   272,   215,   172,   137,
      110,    87,    70,    56,    45,    36,    29,    23,    18,    15,
};

static long proc_field(pid_t pid, const char *key) {
    char path[64], line[256];
    snprintf(path, sizeof path, "/proc/%d/sched", pid);
    FILE *f = fopen(path, "r");
    long v = -1;
    while (f && fgets(line, sizeof line, f))
        if (strncmp(line, key, strlen(key)) == 0) {
            char *c = strchr(line, ':');
            v = c ? (long)atof(c + 1) : -1;
        }
    if (f) fclose(f);
    return v;
}

int main(int argc, char **argv) {
    int secs = atoi(argv[1]), n = argc - 2;
    volatile unsigned long *work = mmap(0, 4096, PROT_READ | PROT_WRITE,
                                        MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    volatile int *go = (volatile int *)(work + 64);
    pid_t pid[16];
    int nice_of[16], w[16];
    int base = getpriority(PRIO_PROCESS, 0);

    for (int i = 0; i < n; i++) {
        const char *s = argv[i + 2];
        nice_of[i] = base;
        if (s[0] == '+') nice_of[i] = base + atoi(s + 1);
        if (nice_of[i] > 19) nice_of[i] = 19;
        w[i] = strcmp(s, "idle") == 0 ? 3 : weight[nice_of[i] + 20];   // WEIGHT_IDLEPRIO = 3
        pid[i] = fork();
        if (pid[i] == 0) {
            cpu_set_t set;
            CPU_ZERO(&set);
            CPU_SET(0, &set);                       // everyone on CPU 0
            sched_setaffinity(0, sizeof set, &set);
            struct sched_param p = {0};
            if (strcmp(s, "idle") == 0) sched_setscheduler(0, SCHED_IDLE, &p);
            else if (strcmp(s, "batch") == 0) sched_setscheduler(0, SCHED_BATCH, &p);
            else setpriority(PRIO_PROCESS, 0, nice_of[i]);
            while (!*go) ;                          // start together
            for (;;) work[i * 8]++;                 // burn CPU, count progress
        }
    }
    usleep(200000);
    *go = 1;
    sleep(secs);
    long rt[16], inv[16];
    double total = 0, wsum = 0;
    for (int i = 0; i < n; i++) {
        rt[i] = proc_field(pid[i], "se.sum_exec_runtime");   // ms
        inv[i] = proc_field(pid[i], "nr_involuntary_switches");
        total += rt[i];
        wsum += w[i];
    }
    for (int i = 0; i < n; i++) kill(pid[i], SIGKILL);
    for (int i = 0; i < n; i++) waitpid(pid[i], 0, 0);
    for (int i = 0; i < n; i++) {
        const char *s = argv[i + 2];
        char label[32];
        if (strcmp(s, "idle") == 0) snprintf(label, sizeof label, "SCHED_IDLE");
        else if (strcmp(s, "batch") == 0) snprintf(label, sizeof label, "SCHED_BATCH n%d", nice_of[i]);
        else snprintf(label, sizeof label, "nice %d", nice_of[i]);
        printf("%-14s w %3d  cpu %4ld ms  %4.1f%% (predicted %4.1f%%)  preempted %3ld\n",
               label, w[i], rt[i], 100.0 * rt[i] / total, 100.0 * w[i] / wsum, inv[i]);
    }
    return 0;
}
