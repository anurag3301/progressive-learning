// linux12: save 200 small notes, with and without waiting for the disk.
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static double save_notes(int wait_for_disk) {
    char note[100];
    memset(note, 'x', sizeof note);
    int fd = open("notes.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) { perror("open"); return -1; }
    double start = now_ms();
    for (int i = 0; i < 200; i++) {
        if (write(fd, note, sizeof note) != sizeof note) perror("write");
        if (wait_for_disk && fsync(fd) != 0) perror("fsync");
    }
    double ms = now_ms() - start;
    close(fd);
    return ms;
}

int main(void) {
    double a = save_notes(0);
    double b = save_notes(1);
    printf("write only:     %8.3f ms per note\n", a / 200);
    printf("write + fsync:  %8.3f ms per note\n", b / 200);
}
