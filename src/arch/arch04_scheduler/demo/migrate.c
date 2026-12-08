// migrate.c: three CPU hogs on two CPUs, unpinned. The load balancer has to keep
// moving them around; /proc/<pid>/sched counts migrations and switches.
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static long field(pid_t pid, const char *key) {
    char path[64], line[256];
    snprintf(path, sizeof path, "/proc/%d/sched", pid);
    FILE *f = fopen(path, "r");
    long v = -1;
    while (f && fgets(line, sizeof line, f))
        if (strncmp(line, key, strlen(key)) == 0) v = (long)atof(strchr(line, ':') + 1);
    if (f) fclose(f);
    return v;
}

int main(void) {
    enum { N = 3 };
    pid_t pid[N];
    for (int i = 0; i < N; i++)
        if ((pid[i] = fork()) == 0)
            for (volatile unsigned long x = 0;; x++) ;
    sleep(3);
    for (int i = 0; i < N; i++)
        printf("hog %d: cpu %5ld ms  migrations %4ld  involuntary switches %5ld\n", i,
               field(pid[i], "se.sum_exec_runtime"), field(pid[i], "se.nr_migrations"),
               field(pid[i], "nr_involuntary_switches"));
    for (int i = 0; i < N; i++) kill(pid[i], SIGKILL);
    while (wait(0) > 0) ;
    return 0;
}
