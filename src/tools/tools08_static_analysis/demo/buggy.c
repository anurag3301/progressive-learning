/* buggy.c: a small record parser with 13 planted bugs, B1..B13 (hand-written for
 * tools08). Which compiler warning or analyzer finds which one? */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct rec {
    char name[8];
    int score;
};

static const int bonus[4] = {0, 5, 10, 20};

static char grade(int score) {
    if (score >= 90) return 'A';
    if (score >= 50) return 'B';
}                                            /* B1: no return when score < 50 */

static const char *kind(int k) {
    const char *s = "other";
    switch (k) {
    case 0: s = "zero";                      /* B2: falls through into case 1 */
    case 1: s = "one"; break;
    }
    return s;
}

static int level_of(const char *arg) {
    int level;
    if (arg[0] == 'v') level = 2;
    else if (arg[0] == 'q') level = 0;
    return level;                            /* B3: uninitialised if arg is "x" */
}

static int in_range(int i, size_t n) {
    return i < n;                            /* B4: -1 < n is false (-1 becomes huge) */
}

static struct rec *make(const char *name, int score) {
    struct rec *r = malloc(sizeof *r);
    r->score = score;                        /* B5: malloc may return NULL */
    if (strlen(name) >= sizeof r->name)
        return NULL;                         /* B6: leaks r */
    strcpy(r->name, name);
    return r;
}

static int average(const int *v, int n) {
    double sum = 0;
    for (int i = 0; i < n; i++) {
        int sum = v[i];                      /* B7: shadows the outer sum */
        (void)sum;
    }
    int avg = sum / n;                       /* B8: double -> int, silently */
    return avg;
}

int main(int argc, char **argv) {
    const char *arg = argc > 1 ? argv[1] : "x";
    int idx = argc > 2 ? atoi(argv[2]) : 1;
    int scores[4];
    for (int i = 0; i <= 4; i++)             /* B9: writes scores[4] */
        scores[i] = 40 + 10 * i;
    size_t n = 4;
    printf("%d scores\n", n);                /* B10: %d for a size_t */
    struct rec *r = make("ada", scores[3]);
    if (r->score = 0)                        /* B11: = instead of == */
        puts("zero score");
    free(r);
    int last = r->score;                     /* B12: r used after free */
    printf("%c %s %d %d %d\n", grade(scores[0]), kind(idx), level_of(arg),
           in_range(-1, n), last);
    printf("bonus %d, average %d\n", bonus[idx], average(scores, 4));
    return 0;                                /* B13: bonus[idx]: idx comes from argv */
}
