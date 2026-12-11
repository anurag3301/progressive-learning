// tools03: a "cache" that never evicts. No leak: everything is freed at exit.
// But memory grows the whole run. massif shows where it comes from.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define RECORDS 4000

static char *make_record(int i) {
    char *r = malloc(1024);         // one 1 KiB record per request
    snprintf(r, 1024, "record %d", i);
    return r;
}

static char **cache_grow(char **cache, int n) {
    return realloc(cache, (n + 1) * sizeof *cache);
}

int main(void) {
    char **cache = NULL;
    char *scratch = malloc(256 * 1024);   // a fixed 256 KiB work buffer
    memset(scratch, 0, 256 * 1024);
    for (int i = 0; i < RECORDS; i++) {
        cache = cache_grow(cache, i);
        cache[i] = make_record(i);
    }
    printf("%d records cached, last: %s\n", RECORDS, cache[RECORDS - 1]);
    for (int i = 0; i < RECORDS; i++)
        free(cache[i]);
    free(cache);
    free(scratch);
    return 0;
}
