/* fixed.c: buggy.c with B1..B13 fixed (hand-written for tools08). Builds with
 * -Wall -Wextra -Wshadow -Wconversion -Werror, -fanalyzer and clang --analyze. */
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
    return 'C';                              /* B1 */
}

static const char *kind(int k) {
    switch (k) {                             /* B2: no fall-through */
    case 0: return "zero";
    case 1: return "one";
    default: return "other";
    }
}

static int level_of(const char *arg) {
    int level = 1;                           /* B3: a default */
    if (arg[0] == 'v') level = 2;
    else if (arg[0] == 'q') level = 0;
    return level;
}

static int in_range(int i, size_t n) {
    return i >= 0 && (size_t)i < n;          /* B4 */
}

static struct rec *make(const char *name, int score) {
    if (strlen(name) >= sizeof ((struct rec *)0)->name)
        return NULL;                         /* B6: check before allocating */
    struct rec *r = malloc(sizeof *r);
    if (!r)
        return NULL;                         /* B5 */
    r->score = score;
    strcpy(r->name, name);
    return r;
}

static int average(const int *v, int n) {
    long sum = 0;                            /* B8: integer maths, no hidden conversion */
    for (int i = 0; i < n; i++)
        sum += v[i];                         /* B7: one sum */
    return (int)(sum / n);
}

int main(int argc, char **argv) {
    const char *arg = argc > 1 ? argv[1] : "x";
    int idx = argc > 2 ? atoi(argv[2]) : 1;
    int scores[4];
    for (int i = 0; i < 4; i++)              /* B9 */
        scores[i] = 40 + 10 * i;
    size_t n = 4;
    printf("%zu scores\n", n);               /* B10 */
    struct rec *r = make("ada", scores[3]);
    if (!r)
        return 1;
    if (r->score == 0)                       /* B11 */
        puts("zero score");
    int last = r->score;
    free(r);                                 /* B12: freed after the last use */
    printf("%c %s %d %d %d\n", grade(scores[0]), kind(idx), level_of(arg),
           in_range(-1, n), last);
    if (!in_range(idx, 4)) {                 /* B13 */
        fflush(stdout);
        fprintf(stderr, "bad index %d\n", idx);
        return 1;
    }
    printf("bonus %d, average %d\n", bonus[idx], average(scores, 4));
    return 0;
}
