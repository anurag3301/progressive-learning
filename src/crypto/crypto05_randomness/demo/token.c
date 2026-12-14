// token.c: "secure" tokens from rand(), seeded with the time. Never do this.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static void token(char *out) {
    sprintf(out, "%08x%08x%08x%08x", rand(), rand(), rand(), rand());
}

int main(void) {
    srand((unsigned)time(NULL));   // the seed is the current second
    char t[40];
    token(t);
    printf("reset token for alice: %s\n", t);   // alice sees her own token
    token(t);
    printf("reset token for admin: %s\n", t);   // the admin's token stays secret
    return 0;
}
