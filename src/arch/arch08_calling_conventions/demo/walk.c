/* Walk the chain of saved frame pointers by hand: this is a backtrace. */
#include <stdio.h>

struct frame {
    struct frame *up;      /* [rbp]     the caller's saved rbp */
    void *ret;             /* [rbp + 8] the return address     */
};

__attribute__((noinline)) void walk(void) {
    struct frame *f = __builtin_frame_address(0);
    for (int i = 0; i < 3; i++) {      /* walk, inner, middle */
        printf("#%d  frame %p  returns to %p\n", i, (void *)f, f->ret);
        f = f->up;
    }
}
__attribute__((noinline)) void inner(void)  { walk();  puts("inner done"); }
__attribute__((noinline)) void middle(void) { inner(); puts("middle done"); }

int main(void) {
    middle();
    return 0;
}
