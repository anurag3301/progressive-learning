/* surprise.c: closing ANY descriptor of a file drops an fcntl lock.
   ./surprise fcntl
   ./surprise flock */
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/file.h>
#include <sys/wait.h>
#include <unistd.h>

static int old_style;                             /* 1 = fcntl, 0 = flock */

static int try_lock(int fd) {
    struct flock whole = { .l_type = F_WRLCK, .l_whence = SEEK_SET };
    return old_style ? fcntl(fd, F_SETLK, &whole) : flock(fd, LOCK_EX | LOCK_NB);
}

static void someone_else_tries(void) {            /* a second process */
    fflush(stdout);
    if (fork() == 0) {
        int fd = open("data", O_RDWR);
        puts(try_lock(fd) == 0 ? "  other process: got the lock!"
                               : "  other process: busy, go away");
        fflush(stdout);
        _exit(0);
    }
    wait(NULL);
}

static void innocent_helper(void) {               /* maybe in a library */
    int fd = open("data", O_RDONLY);
    close(fd);
}

int main(int argc, char **argv) {
    old_style = argc > 1 && strcmp(argv[1], "fcntl") == 0;
    int fd = open("data", O_RDWR | O_CREAT, 0644);

    puts(try_lock(fd) == 0 ? "I have the lock" : "no lock");
    someone_else_tries();
    puts("I call a helper that opens and closes the same file");
    innocent_helper();
    someone_else_tries();
    unlink("data");
    return 0;
}
