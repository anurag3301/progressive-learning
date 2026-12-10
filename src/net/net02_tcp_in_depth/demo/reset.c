/* net02: an abortive close. Closing a socket that still has unread data makes
 * Linux send RST instead of FIN; the peer sees ECONNRESET. */
#include "common.h"

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    int lfd = listener(0, 16, 1);
    int c = dial(port_of(lfd));
    int s = accept(lfd, NULL, NULL);
    (void)!write(c, "request", 7);
    usleep(50000);
    close(s);                           /* server never read "request" */
    usleep(50000);
    char buf[16];
    ssize_t n = read(c, buf, sizeof buf);
    printf("client read() = %zd, %s\n", n, n < 0 ? strerror(errno) : "no error");
    printf("client state: %s\n", state(c));
    return 0;
}
