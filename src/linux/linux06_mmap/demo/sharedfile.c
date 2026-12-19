// sharedfile.c: MAP_SHARED writes reach the file; MAP_PRIVATE writes do not (copy-on-write).
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static void file_says(const char *when) {
    char buf[64] = {0};
    int fd = open("data.txt", O_RDONLY);
    read(fd, buf, sizeof buf - 1);
    close(fd);
    printf("%-28s file: %s", when, buf);
}

int main(void) {
    int fd = open("data.txt", O_RDWR | O_CREAT | O_TRUNC, 0644);
    write(fd, "hello, page cache\n", 18);
    char *priv = mmap(NULL, 18, PROT_READ | PROT_WRITE, MAP_PRIVATE, fd, 0);
    char *shr = mmap(NULL, 18, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    file_says("start:");

    memcpy(priv, "PRIVATE", 7);          // the first write copies the page for us alone
    file_says("after write via MAP_PRIVATE:");
    printf("%-28s map:  %.18s", "", priv);

    memcpy(shr, "HELLO", 5);             // a store into the page cache page itself
    file_says("after write via MAP_SHARED:");

    pwrite(fd, "PAGE", 4, 7);            // write() goes to the same page cache page
    printf("%-28s map:  %.18s", "after pwrite() to the file:", shr);

    msync(shr, 18, MS_SYNC);             // only needed to force the data to the disk now
    munmap(priv, 18);
    munmap(shr, 18);
    close(fd);
    return 0;
}
