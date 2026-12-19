// lazy.c: watch puts' GOT entry before and after the first call (see run.sh, gdb).
#include <stdio.h>

__attribute__((noinline)) void after(void) {
    __asm__ volatile("");                    // a place for a breakpoint after puts
}

int main(void) {
    puts("first call");
    after();
    puts("second call");
    return 0;
}
