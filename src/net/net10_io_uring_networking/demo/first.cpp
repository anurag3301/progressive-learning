// first.cpp: four requests, one syscall. Watch the order of the completions.
#include "uring.h"

int main() {
    Ring ring(8);
    int p[2];
    if (pipe(p) < 0) return 1;
    char in[16] = {};

    ring.get(IORING_OP_READ, p[0], in, sizeof in, 1);       // the pipe is still empty
    ring.get(IORING_OP_NOP, -1, nullptr, 0, 2);             // does nothing
    ring.get(IORING_OP_RECV, 99, in, sizeof in, 3);         // there is no fd 99
    ring.get(IORING_OP_WRITE, p[1], "hello", 5, 4);         // fills the pipe

    int n = ring.enter(4);                                  // submit 4, wait for 4
    printf("submitted %d requests with %ld syscall\n", n, ring.enters);
    ring.drain([](const io_uring_cqe& c) {
        printf("user_data %llu  res %3d  %s\n", c.user_data, c.res, c.res < 0 ? strerror(-c.res) : "ok");
    });
    printf("the read got: %s\n", in);
    return 0;
}
