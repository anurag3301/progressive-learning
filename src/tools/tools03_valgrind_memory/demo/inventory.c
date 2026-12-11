// tools03: a tiny inventory with two memory bugs that never show up in a normal run.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct item {
    char *name;
    int count;
};

static struct item *item_new(const char *name, int count) {
    struct item *it = malloc(sizeof *it);
    it->name = strdup(name);
    it->count = count;
    return it;
}

static void item_free(struct item *it) {
    free(it);                       // BUG 1 (leak): it->name is never freed
}

int main(void) {
    const char *names[] = {"bolts", "nuts", "washers"};
    int n = 3;
    struct item **items = malloc(n * sizeof *items);
    int *counts = malloc(n * sizeof *counts);
    for (int i = 0; i < n; i++) {
        items[i] = item_new(names[i], (i + 1) * 10);
        counts[i] = items[i]->count;
    }
    int total = 0;
    for (int i = 0; i <= n; i++)    // BUG 2 (invalid read): i == n is past the end
        total += counts[i];
    printf("%d items, total %d\n", n, total);
    for (int i = 0; i < n; i++)
        item_free(items[i]);
    free(items);
    free(counts);
    return 0;
}
