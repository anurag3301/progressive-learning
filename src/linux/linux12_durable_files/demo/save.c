// linux12: two ways to save a settings file. With "crash", the program dies in the middle.
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void check(int ok, const char *what) {
    if (!ok) { perror(what); exit(1); }
}

static void write_all(int fd, const char *text) {
    size_t n = strlen(text);
    check(write(fd, text, n) == (ssize_t)n, "write");
}

static void maybe_crash(int crash) {
    if (crash) { printf("crash!\n"); fflush(stdout); _exit(1); }
}

static void save_naive(const char *text, int crash) {
    int fd = open("settings.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);   // old text: gone
    check(fd >= 0, "open");
    maybe_crash(crash);
    write_all(fd, text);
    close(fd);
}

static void save_safely(const char *text, int crash) {
    int fd = open("settings.tmp", O_WRONLY | O_CREAT | O_TRUNC, 0644);   // 1. a new file
    check(fd >= 0, "open");
    write_all(fd, text);
    check(fsync(fd) == 0, "fsync");                                      // 2. wait for the disk
    close(fd);
    maybe_crash(crash);
    check(rename("settings.tmp", "settings.txt") == 0, "rename");        // 3. swap the names

    int dir = open(".", O_RDONLY | O_DIRECTORY);                         // 4. save the new name
    check(dir >= 0, "open dir");
    check(fsync(dir) == 0, "fsync dir");
    close(dir);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: save naive|safe TEXT [crash]\n"); return 2; }
    char text[200];
    snprintf(text, sizeof text, "%s\n", argv[2]);
    int crash = argc > 3;
    if (strcmp(argv[1], "naive") == 0) save_naive(text, crash);
    else save_safely(text, crash);
}
