// linux11: our own mutex: one int and the futex syscall. For learning, not for work.
// 0 = free, 1 = taken, 2 = taken and somebody may be sleeping
// (the idea comes from Ulrich Drepper's paper "Futexes Are Tricky")
#include <linux/futex.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>

atomic_int door = 0;
long count = 0;
int use_lock = 1;

void lock(void) {
    int seen = 0;
    if (atomic_compare_exchange_strong(&door, &seen, 1))
        return;
    while (atomic_exchange(&door, 2) != 0)
        syscall(SYS_futex, &door, FUTEX_WAIT_PRIVATE, 2, NULL);
}

void unlock(void) {
    if (atomic_exchange(&door, 0) == 2)
        syscall(SYS_futex, &door, FUTEX_WAKE_PRIVATE, 1);
}

void *worker(void *arg) {
    for (int i = 0; i < 1000000; i++) {
        if (use_lock) lock();
        *(volatile long *)&count += 1;
        if (use_lock) unlock();
    }
    return arg;
}

int main(int argc, char **argv) {
    use_lock = !(argc > 1 && strcmp(argv[1], "nolock") == 0);
    pthread_t a, b;
    pthread_create(&a, NULL, worker, NULL);
    pthread_create(&b, NULL, worker, NULL);
    pthread_join(a, NULL);
    pthread_join(b, NULL);
    printf("%s: count = %ld\n", use_lock ? "with our lock" : "without a lock", count);
}
