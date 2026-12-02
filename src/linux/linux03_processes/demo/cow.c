// Copy-on-write, measured: fork a process with 256 MiB of touched memory,
// then count page faults in the child while it writes to every page.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static long minflt(void) {
    struct rusage r;
    getrusage(RUSAGE_SELF, &r);
    return r.ru_minflt;
}

int main(void) {
    size_t size = 256u << 20, page = (size_t)sysconf(_SC_PAGESIZE);
    char* buf = malloc(size);
    memset(buf, 1, size);                                    // really touch every page
    printf("parent: %zu MiB touched = %zu pages of %zu bytes\n", size >> 20, size / page, page);

    fflush(stdout);                                          // before fork, always
    double t0 = now_ms();
    pid_t pid = fork();
    if (pid == 0) {
        double t1 = now_ms();
        long f0 = minflt();
        for (size_t i = 0; i < size; i += page) buf[i] = 2;  // write 1 byte per page
        long f1 = minflt();
        double t2 = now_ms();
        printf("child : fork took %.2f ms\n", t1 - t0);
        printf("child : 1st write pass -> %ld page faults, %.1f ms\n", f1 - f0, t2 - t1);
        f0 = minflt();
        t1 = now_ms();
        for (size_t i = 0; i < size; i += page) buf[i] = 3;  // pages are private now
        printf("child : 2nd write pass -> %ld page faults, %.1f ms\n", minflt() - f0, now_ms() - t1);
        fflush(stdout);                                      // _exit does not flush stdio
        _exit(0);
    }
    waitpid(pid, NULL, 0);
    printf("parent: buf[0] is still %d\n", buf[0]);
    return 0;
}
