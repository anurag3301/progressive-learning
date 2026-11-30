// offsets.c: two fds sharing one file offset (dup, fork) vs two fds with their
// own offsets (two opens), and O_APPEND.
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static void show(const char* path) {
    char buf[64] = {0};
    int fd = open(path, O_RDONLY);
    ssize_t n = read(fd, buf, sizeof buf - 1);
    close(fd);
    printf("  %s contains \"%.*s\"\n", path, (int)n, buf);
}

static long pos(int fd) { return (long)lseek(fd, 0, SEEK_CUR); }

int main(void) {
    // 1. open twice: two open file descriptions, two offsets
    int a = open("two.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int b = open("two.txt", O_WRONLY);
    write(a, "AAAA", 4);
    write(b, "BB", 2);
    printf("open twice: fd %d at offset %ld, fd %d at offset %ld\n", a, pos(a), b, pos(b));
    show("two.txt");

    // 2. dup: one open file description, one shared offset
    int c = open("dup.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int d = dup(c);
    write(c, "AAAA", 4);
    write(d, "BB", 2);
    printf("dup:        fd %d at offset %ld, fd %d at offset %ld\n", c, pos(c), d, pos(d));
    show("dup.txt");

    // 3. fork: the child's fd table points at the same descriptions
    int e = open("fork.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fork() == 0) {
        write(e, "child ", 6);
        _exit(0);
    }
    wait(NULL);
    write(e, "parent", 6);
    printf("fork:       parent's fd %d is at offset %ld after the child wrote\n", e, pos(e));
    show("fork.txt");

    // 4. O_APPEND: separate descriptions, but every write goes to the end
    int f = open("log.txt", O_WRONLY | O_CREAT | O_TRUNC | O_APPEND, 0644);
    int g = open("log.txt", O_WRONLY | O_APPEND);
    write(f, "AAAA", 4);
    write(g, "BB", 2);
    printf("O_APPEND:   fd %d at offset %ld, fd %d at offset %ld\n", f, pos(f), g, pos(g));
    show("log.txt");

    // what the kernel reports for one fd
    char path[64], info[256] = {0};
    snprintf(path, sizeof path, "/proc/self/fdinfo/%d", d);
    int fi = open(path, O_RDONLY);
    ssize_t n = read(fi, info, sizeof info - 1);
    printf("/proc/self/fdinfo/%d:\n%.*s", d, (int)n, info);
    return 0;
}
