// linux04: a worker with no shutdown handling. It writes one record every
// 100 ms through stdio. SIGTERM's default action kills it on the spot.
#include <stdio.h>
#include <unistd.h>

int main(void) {
    FILE* log = fopen("naive.log", "w");
    for (int i = 1;; ++i) {
        fprintf(log, "record %d\n", i);        // sits in a 4 KiB stdio buffer
        usleep(100000);
    }
}
