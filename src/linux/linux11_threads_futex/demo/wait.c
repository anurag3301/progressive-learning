// linux11: main holds the lock for one second, and the worker has to wait.
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>

pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;

void *worker(void *arg) {
    pthread_mutex_lock(&m);
    puts("worker: got the lock");
    pthread_mutex_unlock(&m);
    return arg;
}

int main(void) {
    pthread_t t;
    pthread_mutex_lock(&m);
    pthread_create(&t, NULL, worker, NULL);
    sleep(1);
    puts("main: giving the lock back");
    pthread_mutex_unlock(&m);
    pthread_join(t, NULL);
}
