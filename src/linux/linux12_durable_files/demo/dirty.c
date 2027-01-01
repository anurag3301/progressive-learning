// linux12: write 40 MB and ask the kernel how much is still waiting for the disk.
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static void show(const char *when) {
    char line[200];
    FILE *f = fopen("/proc/meminfo", "r");
    while (f && fgets(line, sizeof line, f))
        if (strncmp(line, "Dirty:", 6) == 0) printf("%-13s %s", when, line);
    if (f) fclose(f);
}

int main(void) {
    static char mb[1 << 20];
    memset(mb, 'x', sizeof mb);
    int fd = open("big.bin", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) { perror("open"); return 1; }

    show("before");
    for (int i = 0; i < 40; i++)
        if (write(fd, mb, sizeof mb) != sizeof mb) perror("write");
    show("after write");
    if (fsync(fd) != 0) perror("fsync");
    show("after fsync");
    close(fd);
}
