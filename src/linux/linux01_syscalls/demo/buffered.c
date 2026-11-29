#include <stdio.h>

int main(int argc, char **argv) {
    for (int i = 1; i <= 3; i++) {
        printf("line %d\n", i);
        if (argc > 1) fflush(stdout);                     /* ./buffered flush */
    }
    return 0;
}
