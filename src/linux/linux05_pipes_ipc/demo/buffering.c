// linux05: stdio buffering changes when stdout is a pipe.
#include <stdio.h>
#include <unistd.h>

int main(void) {
    printf("1. printf to stdout\n");
    fprintf(stderr, "2. fprintf to stderr\n");
    printf("3. printf to stdout\n");
    fprintf(stderr, "4. fprintf to stderr (stdout is %s)\n",
            isatty(STDOUT_FILENO) ? "a terminal" : "not a terminal");
    return 0;
}
