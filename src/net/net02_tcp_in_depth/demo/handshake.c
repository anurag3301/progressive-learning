/* net02: the life of one connection, read back with TCP_INFO. What the
 * handshake negotiated, how many segments it took, how sequence numbers
 * advance (SYN and FIN take one each), and the states of an orderly close.
 * Then a second connection carries 8 MB, to watch the congestion window. */
#include "common.h"
#include <sys/wait.h>

static void seq(const char *when, int fd) {
    struct tcp_info ti = info(fd);
    printf("%-22s segs out %u, in %u; bytes_acked %llu\n", when,
           ti.tcpi_segs_out, ti.tcpi_segs_in, (unsigned long long)ti.tcpi_bytes_acked);
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    int lfd = listener(0, 16, 1);       /* port 0: the kernel picks one */
    int port = port_of(lfd);
    int c = dial(port);                 /* SYN, SYN-ACK, ACK: done by the kernel */
    int s = accept(lfd, NULL, NULL);
    usleep(20000);

    struct tcp_info ti = info(c);
    printf("client after connect: %s\n", STATES[ti.tcpi_state]);
    printf("  options: %s%s%s\n",
           ti.tcpi_options & TCPI_OPT_TIMESTAMPS ? "timestamps " : "",
           ti.tcpi_options & TCPI_OPT_SACK ? "sack " : "",
           ti.tcpi_options & TCPI_OPT_WSCALE ? "wscale" : "");
    printf("  window scale: send %u, receive %u\n", ti.tcpi_snd_wscale, ti.tcpi_rcv_wscale);
    printf("  advmss %u, mss %u, cwnd %u segments, rtt %u us\n",
           ti.tcpi_advmss, ti.tcpi_snd_mss, ti.tcpi_snd_cwnd, ti.tcpi_rtt);
    printf("  peer's receive window %u bytes\n", ti.tcpi_snd_wnd);
    seq("client, handshake:", c);
    seq("server, handshake:", s);

    char buf[16];
    (void)!write(c, "hello", 5);        /* 5 bytes of data */
    printf("server read %zd bytes\n", read(s, buf, sizeof buf));
    usleep(20000);
    seq("client, after hello:", c);

    shutdown(c, SHUT_WR);               /* client sends FIN: the active closer */
    usleep(1000);
    printf("client sent FIN:    client %-11s server %s\n", state(c), state(s));
    usleep(100000);
    printf("100 ms later:       client %-11s server %s\n", state(c), state(s));
    seq("client, FIN acked:", c);
    printf("server read() = %zd (end of file)\n", read(s, buf, 1));
    close(s);                           /* server sends its FIN */
    usleep(20000);
    printf("server closed too:  client %s\n", state(c));
    int cport = port_of(c);
    close(c);
    ss("-tano state time-wait", cport);

    /* a second connection: 8 MB in blocking writes, a child reads them */
    int c2 = dial(port);
    int s2 = accept(lfd, NULL, NULL);
    if (fork() == 0) {
        close(c2);
        static char rb[1 << 16];
        while (read(s2, rb, sizeof rb) > 0) {}
        _exit(0);
    }
    close(s2);
    static char wb[1 << 16];
    memset(wb, 'x', sizeof wb);
    for (int i = 0; i < 128; i++)
        if (write(c2, wb, sizeof wb) != sizeof wb) DIE("write");
    ti = info(c2);
    printf("after 8 MB: mss %u, cwnd %u segments, data segs out %u, retransmits %u\n",
           ti.tcpi_snd_mss, ti.tcpi_snd_cwnd, ti.tcpi_data_segs_out, ti.tcpi_total_retrans);
    close(c2);
    wait(NULL);
    close(lfd);
    return 0;
}
