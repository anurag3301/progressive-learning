// greet.c: a tiny shared library. Built with -fPIC -shared into libgreet.so.1.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "greet.h"

void greet(const char *who) {
    char *msg = malloc(strlen(who) + 8);     // one malloc, so the spy has something to see
    strcpy(msg, "hello, ");
    strcat(msg, who);
    puts(msg);
    free(msg);
}
