// leak.c: forget close() and the fd table fills up (EMFILE).
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>

int main(void) {
    struct rlimit rl;
    getrlimit(RLIMIT_NOFILE, &rl);
    printf("RLIMIT_NOFILE: soft %llu, hard %llu\n",
           (unsigned long long)rl.rlim_cur, (unsigned long long)rl.rlim_max);
    int opened = 0, fd;
    while ((fd = open("/dev/null", O_RDONLY)) >= 0)   // never closed: a leak
        opened++;
    printf("opened %d fds, last open failed: errno=%d (%s)\n", opened, errno, strerror(errno));
    return 0;
}
