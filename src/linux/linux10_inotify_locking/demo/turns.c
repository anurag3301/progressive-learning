/* turns.c: A holds the lock for one second, B has to wait.
   ./turns        A unlocks normally
   ./turns kill   A is killed while it holds the lock */
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <sys/file.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static struct timespec t0;
static void say(const char *who, const char *what) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    long ms = (t.tv_sec - t0.tv_sec) * 1000 + (t.tv_nsec - t0.tv_nsec) / 1000000;
    printf("%5ld ms  %s: %s\n", ms, who, what);
    fflush(stdout);
}

int main(int argc, char **argv) {
    (void)argv;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    pid_t a = fork();
    if (a == 0) {                                 /* process A */
        int fd = open("door", O_RDWR | O_CREAT, 0644);
        flock(fd, LOCK_EX);
        say("A", "I have the lock");
        sleep(argc > 1 ? 60 : 1);
        say("A", "done, unlocking");
        flock(fd, LOCK_UN);
        _exit(0);
    }
    pid_t b = fork();
    if (b == 0) {                                 /* process B */
        usleep(200000);
        int fd = open("door", O_RDWR | O_CREAT, 0644);
        say("B", "I want the lock");
        flock(fd, LOCK_EX);
        say("B", "I have the lock");
        _exit(0);
    }
    if (argc > 1) {
        sleep(1);
        say("kill", "A dies without unlocking");
        kill(a, SIGKILL);
    }
    while (wait(NULL) > 0) {}
    unlink("door");
    return 0;
}
