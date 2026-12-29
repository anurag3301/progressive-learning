// linux11: two threads in one process. What is shared, and what is not?
#define _GNU_SOURCE
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>

int shared = 0;

void *worker(void *arg) {
    int mine = 0;
    shared = 42;
    printf("worker: pid %d  tid %d  &shared %p  &mine %p\n",
           getpid(), gettid(), (void *)&shared, (void *)&mine);
    return arg;
}

int main(void) {
    int mine = 0;
    pthread_t t;
    printf("main:   pid %d  tid %d  &shared %p  &mine %p\n",
           getpid(), gettid(), (void *)&shared, (void *)&mine);
    pthread_create(&t, NULL, worker, NULL);
    pthread_join(t, NULL);
    printf("main:   shared is now %d\n", shared);
}
