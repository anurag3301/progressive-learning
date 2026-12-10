/* net02: the kernel completes handshakes without accept(). listen(fd, 2) and
 * never call accept; start 5 non-blocking connects and see which complete. */
#include "common.h"
#include <poll.h>

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    int lfd = listener(0, 2, 1);     /* backlog 2, and we never accept */
    int port = port_of(lfd);
    int c[5];
    for (int i = 0; i < 5; i++) {
        c[i] = socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK, 0);
        struct sockaddr_in a = loop_addr(port);
        int r = connect(c[i], (struct sockaddr *)&a, sizeof a);
        printf("client %d: connect() = %d (%s)\n", i, r, r ? strerror(errno) : "ok");
    }
    usleep(300000);
    for (int i = 0; i < 5; i++) {
        struct pollfd p = {c[i], POLLOUT, 0};
        poll(&p, 1, 0);
        printf("client %d after 0.3 s: %-11s %s\n", i, state(c[i]),
               p.revents & POLLOUT ? "writable: handshake done" : "still waiting");
    }
    ss("-tln", port);                   /* look while the sockets exist */
    return 0;
}
