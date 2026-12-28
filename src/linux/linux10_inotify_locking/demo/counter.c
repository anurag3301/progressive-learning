/* counter.c: add 1 to the number in a file, many times.
   ./counter FILE TIMES [lock] */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/file.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int fd = open(argv[1], O_RDWR);
    if (fd < 0) { perror(argv[1]); return 1; }
    int times = atoi(argv[2]), use_lock = argc > 3;
    char buf[16] = "";

    for (int i = 0; i < times; i++) {
        if (use_lock) flock(fd, LOCK_EX);

        pread(fd, buf, 9, 0);                     /* read the number */
        int n = atoi(buf) + 1;                    /* add one         */
        snprintf(buf, sizeof buf, "%08d\n", n);
        pwrite(fd, buf, 9, 0);                    /* write it back   */

        if (use_lock) flock(fd, LOCK_UN);
    }
    return 0;
}
