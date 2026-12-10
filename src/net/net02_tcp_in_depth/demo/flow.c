/* net02: flow control. The server accepts but never reads. The client writes
 * without blocking until the kernel says EAGAIN: both buffers are full and the
 * receiver advertises a zero window. Then the server reads and room returns. */
#include "common.h"

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    int lfd = listener(0, 16, 1);
    int port = port_of(lfd);
    int c = dial(port);
    int s = accept(lfd, NULL, NULL);
    fcntl(c, F_SETFL, O_NONBLOCK);

    static char buf[1 << 16];
    memset(buf, 'x', sizeof buf);
    long total = 0;
    int calls = 0;
    for (;;) {
        ssize_t n = write(c, buf, sizeof buf);
        if (n < 0) {
            printf("write #%d: -1 %s\n", calls + 1, strerror(errno));
            break;
        }
        total += n;
        calls++;
    }
    usleep(200000);
    struct tcp_info ci = info(c), si = info(s);
    printf("accepted by the kernel: %ld bytes in %d writes\n", total, calls);
    printf("server window advertised to client: %u bytes\n", ci.tcpi_snd_wnd);
    printf("server receive window: %u, client notsent %u bytes\n",
           si.tcpi_rcv_wnd, ci.tcpi_notsent_bytes);
    ss("-tn", port);

    long got = 0;                       /* the application finally reads */
    while (got < 1 << 20) {
        ssize_t r = read(s, buf, sizeof buf);
        if (r <= 0) DIE("read");
        got += r;
    }
    usleep(100000);
    ssize_t n = write(c, buf, sizeof buf);
    printf("server read %ld bytes; client write now = %zd\n", got, n);
    return 0;
}
