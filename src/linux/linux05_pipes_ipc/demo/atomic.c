// linux05: two writers share one pipe. Are their records kept whole?
// ./atomic N   each writer sends 200 records of N bytes ('A' or 'B');
// the reader checks every N-byte record in the stream for mixed letters.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

enum { RECORDS = 200 };

static void writer(int wfd, char c, size_t n) {
    char* rec = malloc(n);
    memset(rec, c, n);
    for (int i = 0; i < RECORDS; i++)
        if (write(wfd, rec, n) != (ssize_t)n) { perror("write"); _exit(1); }
    _exit(0);
}

int main(int argc, char** argv) {
    size_t n = strtoul(argv[1], NULL, 0);
    int fd[2];
    pipe(fd);
    if (fork() == 0) { close(fd[0]); writer(fd[1], 'A', n); }
    if (fork() == 0) { close(fd[0]); writer(fd[1], 'B', n); }
    close(fd[1]);

    size_t total = 2 * RECORDS * n, got = 0;
    char* all = malloc(total);
    ssize_t r;
    while ((r = read(fd[0], all + got, total - got)) > 0)
        got += r;
    while (wait(NULL) > 0) {}

    int mixed = 0;
    for (size_t off = 0; off + n <= got; off += n)
        if (memchr(all + off, all[off] == 'A' ? 'B' : 'A', n))
            mixed++;
    printf("record %6zu bytes: %zu bytes read, %3d of %d records mixed\n",
           n, got, mixed, 2 * RECORDS);
    return 0;
}
