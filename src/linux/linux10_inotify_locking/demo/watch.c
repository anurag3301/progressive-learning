/* watch.c: sleep until something happens to PATH, then say what.
   ./watch PATH      (a file or a directory; stop it with a signal) */
#include <stdio.h>
#include <sys/inotify.h>
#include <unistd.h>

int main(int argc, char **argv) {
    (void)argc;
    setvbuf(stdout, NULL, _IOLBF, 0);
    int fd = inotify_init1(IN_CLOEXEC);
    if (inotify_add_watch(fd, argv[1], IN_CLOSE_WRITE | IN_MOVED_TO | IN_DELETE_SELF) < 0) {
        perror(argv[1]);
        return 1;
    }

    _Alignas(struct inotify_event) char buf[4096];
    for (;;) {
        ssize_t n = read(fd, buf, sizeof buf);    /* sleeps here */
        for (char *p = buf; p < buf + n; ) {
            struct inotify_event *e = (void *)p;
            const char *name = e->len ? e->name : argv[1];
            if (e->mask & IN_CLOSE_WRITE) printf("  [watch] %s was written\n", name);
            if (e->mask & IN_MOVED_TO)    printf("  [watch] %s was replaced\n", name);
            if (e->mask & IN_DELETE_SELF) printf("  [watch] %s is gone\n", name);
            if (e->mask & IN_IGNORED)     printf("  [watch] this watch is over\n");
            p += sizeof *e + e->len;
        }
    }
}
