// linux11: lock and unlock a mutex a million times. Nobody else wants it.
#include <pthread.h>
#include <stdio.h>

pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;

int main(void) {
    long n = 0;
    for (int i = 0; i < 1000000; i++) {
        pthread_mutex_lock(&m);
        n++;
        pthread_mutex_unlock(&m);
    }
    printf("locked %ld times\n", n);
}
