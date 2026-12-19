// counter.c: a counter in POSIX shared memory, shared by separate processes.
//   ./counter init               create /pl_counter (shm_open + ftruncate)
//   ./counter add MODE N         add 1, N times; MODE = plain | atomic | mutex
//   ./counter show               print the counter
//   ./counter unlink             remove the name (shm_unlink)
#include <fcntl.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

#define NAME "/pl_counter"

struct shared {
    atomic_long n;
    pthread_mutex_t lock;            // must be PTHREAD_PROCESS_SHARED
};

static struct shared *attach(int flags) {
    int fd = shm_open(NAME, flags, 0600);
    if (fd < 0) { perror("shm_open"); exit(1); }
    if (flags & O_CREAT)
        ftruncate(fd, sizeof(struct shared));      // a new object has size 0
    struct shared *s = mmap(NULL, sizeof *s, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (s == MAP_FAILED) { perror("mmap"); exit(1); }
    close(fd);
    return s;
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    if (!strcmp(argv[1], "init")) {
        struct shared *s = attach(O_CREAT | O_RDWR);
        pthread_mutexattr_t a;
        pthread_mutexattr_init(&a);
        pthread_mutexattr_setpshared(&a, PTHREAD_PROCESS_SHARED);
        pthread_mutex_init(&s->lock, &a);
        printf("created %s, %zu bytes\n", NAME, sizeof *s);
    } else if (!strcmp(argv[1], "add") && argc == 4) {
        struct shared *s = attach(O_RDWR);
        long n = atol(argv[3]);
        struct timespec t0, t1;
        clock_gettime(CLOCK_MONOTONIC, &t0);
        for (long i = 0; i < n; i++) {
            if (!strcmp(argv[2], "plain")) {           // load, add, store: not atomic
                long v = atomic_load_explicit(&s->n, memory_order_relaxed);
                atomic_store_explicit(&s->n, v + 1, memory_order_relaxed);
            } else if (!strcmp(argv[2], "atomic")) {   // one lock add instruction
                atomic_fetch_add_explicit(&s->n, 1, memory_order_relaxed);
            } else {                                   // a futex-based lock
                pthread_mutex_lock(&s->lock);
                s->n = s->n + 1;
                pthread_mutex_unlock(&s->lock);
            }
        }
        clock_gettime(CLOCK_MONOTONIC, &t1);
        printf("pid %d: %s x %ld in %.0f ms\n", getpid(), argv[2], n,
               (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6);
    } else if (!strcmp(argv[1], "show")) {
        printf("counter = %ld\n", atomic_load(&attach(O_RDWR)->n));
    } else if (!strcmp(argv[1], "reset")) {
        atomic_store(&attach(O_RDWR)->n, 0);
    } else if (!strcmp(argv[1], "unlink")) {
        shm_unlink(NAME);
    }
    return 0;
}
