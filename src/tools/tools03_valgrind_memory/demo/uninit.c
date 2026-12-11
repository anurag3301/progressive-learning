// tools03: a branch on memory that was never written. Valgrind and MSan see it, ASan does not.
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *level = malloc(4 * sizeof *level);
    for (int i = 0; i < 3; i++)     // BUG: level[3] is never written
        level[i] = i;
    if (level[3] > 2)
        puts("warning: level high");
    else
        puts("level ok");
    free(level);
    return 0;
}
