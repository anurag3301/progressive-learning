// tools04: a small program to trace. It looks for its config file, reads it,
// and counts the lines. Modes:
//   slow       read(2) one byte at a time (a performance bug strace makes obvious)
//   fast       the same with stdio: fgetc on a buffered FILE*
//   loop N     N getppid syscalls, timed (for tracer overhead)
//   wait       sleep, then open the config (a process to attach to)
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

static const char *paths[] = {"/etc/demoapp.conf", "app.conf"};

static int open_config(void) {
    for (int i = 0; i < 2; i++) {
        int fd = open(paths[i], O_RDONLY);
        if (fd >= 0) {
            printf("config: %s\n", paths[i]);
            return fd;
        }
    }
    return -1;
}

static long count_slow(int fd) {
    long lines = 0;
    char c;
    while (read(fd, &c, 1) == 1)       // one syscall per byte
        if (c == '\n')
            lines++;
    return lines;
}

static long count_fast(int fd) {
    FILE *f = fdopen(fd, "r");         // stdio reads 4096 bytes at a time
    long lines = 0;
    int c;
    while ((c = fgetc(f)) != EOF)
        if (c == '\n')
            lines++;
    fclose(f);
    return lines;
}

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

int main(int argc, char **argv) {
    const char *mode = argc > 1 ? argv[1] : "fast";
    if (strcmp(mode, "loop") == 0) {
        long n = argc > 2 ? atol(argv[2]) : 100000;
        double best = 1e9;
        for (int run = 0; run < 3; run++) {    // best of 3
            double t = now();
            for (long i = 0; i < n; i++)
                syscall(SYS_getppid);
            double d = (now() - t) / n;
            if (d < best)
                best = d;
        }
        printf("%ld getppid calls, best of 3: %.0f ns each\n", n, best * 1e9);
        return 0;
    }
    if (strcmp(mode, "wait") == 0)
        sleep(2);
    int fd = open_config();
    if (fd < 0) {
        perror("no config");
        return 1;
    }
    long lines = strcmp(mode, "slow") == 0 ? count_slow(fd) : count_fast(fd);
    printf("%ld lines\n", lines);
    return 0;
}
