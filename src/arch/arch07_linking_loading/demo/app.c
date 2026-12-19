// app.c: uses libgreet.so.1, which the dynamic loader must find at run time.
#include "greet.h"

int main(void) {
    greet("shared library");
    return 0;
}
