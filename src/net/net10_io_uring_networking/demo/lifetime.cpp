// lifetime.cpp: BUG on purpose: the buffer is freed while the kernel still owns it.
#include "uring.h"

int main() {
    Ring ring(8);
    int p[2];
    if (pipe(p) < 0) return 1;

    char* buf = new char[64];
    ring.get(IORING_OP_READ, p[0], buf, 64, 1);
    ring.enter(0);                          // submitted, but the pipe is empty: not complete
    delete[] buf;                           // too early!

    char* note = new char[64];              // malloc may hand out the same memory again
    strcpy(note, "my important note");
    printf("before: %s\n", note);
    if (write(p[1], "XXXXXXXX", 8) != 8) return 1;      // now the read can complete
    ring.enter(1);
    printf("after:  %s\n", note);
    delete[] note;
    return 0;
}
