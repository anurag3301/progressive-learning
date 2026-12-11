<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `gcc` and `ss` (iproute2). Everything runs on loopback as a normal user: instead of a packet capture (which needs root), the programs ask the kernel with `getsockopt(TCP_INFO)`. These outputs are from gcc 13.3 on Ubuntu 24.04 under WSL2, kernel:

```sh
uname -r
```

```output
6.18.33.2-microsoft-standard-WSL2
```

Every program includes this helper. Note `<linux/tcp.h>`: glibc's `<netinet/tcp.h>` has an older, shorter `struct tcp_info`.

```c common.h
/* net02 helpers: a loopback listener, a client, and TCP_INFO printing. */
#pragma once
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <linux/tcp.h>       /* the kernel's struct tcp_info (glibc's is older) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

#define DIE(what) do { perror(what); exit(1); } while (0)

static const char *STATES[] = {"?", "ESTABLISHED", "SYN_SENT", "SYN_RECV",
    "FIN_WAIT1", "FIN_WAIT2", "TIME_WAIT", "CLOSE", "CLOSE_WAIT", "LAST_ACK",
    "LISTEN", "CLOSING"};

static struct sockaddr_in loop_addr(int port) {
    struct sockaddr_in a = {0};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    return a;
}

static int listener(int port, int backlog, int reuse) {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) DIE("socket");
    if (reuse) setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof reuse);
    struct sockaddr_in a = loop_addr(port);
    if (bind(fd, (struct sockaddr *)&a, sizeof a) < 0) DIE("bind");
    if (listen(fd, backlog) < 0) DIE("listen");
    return fd;
}

__attribute__((unused)) static int dial(int port) {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a = loop_addr(port);
    if (connect(fd, (struct sockaddr *)&a, sizeof a) < 0) DIE("connect");
    return fd;
}

static int port_of(int fd) {          /* the port bind() or the kernel chose */
    struct sockaddr_in a;
    socklen_t len = sizeof a;
    getsockname(fd, (struct sockaddr *)&a, &len);
    return ntohs(a.sin_port);
}

static void ss(const char *args, int port) {   /* run ss, filtered on one port */
    char cmd[160];
    fflush(stdout);
    snprintf(cmd, sizeof cmd, "ss %s 'sport = :%d or dport = :%d'", args, port, port);
    if (system(cmd) != 0) perror("ss");
}

static struct tcp_info info(int fd) {
    struct tcp_info ti;
    socklen_t len = sizeof ti;
    memset(&ti, 0, sizeof ti);
    if (getsockopt(fd, IPPROTO_TCP, TCP_INFO, &ti, &len) < 0) DIE("TCP_INFO");
    return ti;
}

__attribute__((unused)) static const char *state(int fd) { return STATES[info(fd).tcpi_state]; }
```

---

## Build, and a few kernel settings

```sh
CC="gcc -O2 -Wall -Wextra"
for p in handshake backlog flow timewait reset; do $CC $p.c -o $p || exit 1; done
```

```output
In file included from reset.c:3:
common.h:52:13: warning: ‘ss’ defined but not used [-Wunused-function]
   52 | static void ss(const char *args, int port) {   /* run ss, filtered on one port */
      |             ^~
```

Harmless: `reset.c` does not call the `ss()` helper.

```sh
cat /proc/sys/net/ipv4/tcp_syn_retries /proc/sys/net/ipv4/tcp_fin_timeout /proc/sys/net/ipv4/tcp_congestion_control
cat /proc/sys/net/ipv4/tcp_rmem /proc/sys/net/ipv4/tcp_wmem
```

```output
6
60
cubic
4096	131072	33554432
4096	16384	4194304
```

SYN retries 6, FIN timeout 60 s, congestion control **CUBIC**; receive and send buffer sizes (min, default, max).

---

## One connection, read back with TCP_INFO

```c handshake.c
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
```

---

## The handshake, data, and an orderly close

```sh
./handshake
```

```output
client after connect: ESTABLISHED
  options: timestamps sack wscale
  window scale: send 10, receive 10
  advmss 65483, mss 32741, cwnd 10 segments, rtt 18 us
  peer's receive window 65483 bytes
client, handshake:     segs out 2, in 1; bytes_acked 1
server, handshake:     segs out 0, in 2; bytes_acked 0
server read 5 bytes
client, after hello:   segs out 3, in 2; bytes_acked 6
client sent FIN:    client FIN_WAIT1   server CLOSE_WAIT
100 ms later:       client FIN_WAIT2   server CLOSE_WAIT
client, FIN acked:     segs out 4, in 3; bytes_acked 7
server read() = 0 (end of file)
server closed too:  client CLOSE
Recv-Q Send-Q Local Address:Port  Peer Address:Port Process
0      0          127.0.0.1:52176    127.0.0.1:34931 timer:(timewait,59sec,0)
after 8 MB: mss 65483, cwnd 14 segments, data segs out 120, retransmits 0
```

- after `connect`: client sent **2** segments (SYN, ACK) and received 1 (SYN-ACK); the server socket shows 0 out, because the listener sent the SYN-ACK
- `bytes_acked 1` with no data: the **SYN uses one sequence number**; after "hello" it is 6, after the FIN 7
- options agreed in the SYNs: timestamps, SACK, window scaling (shift 10 here)
- `advmss 65483` from loopback's 64 KiB MTU; the send MSS starts at about half the peer's window
- FIN_WAIT1, then FIN_WAIT2 once the FIN is ACKed; the server sits in CLOSE_WAIT until it closes
- the client fd then says CLOSE, but `ss` still finds the connection in **TIME_WAIT**, timer 59 s
- the 8 MB transfer: cwnd grew from 10 to 14 segments, no retransmits

---

## The accept queue fills without accept()

```c backlog.c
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
```

```sh
./backlog
```

```output
client 0: connect() = -1 (Operation now in progress)
client 1: connect() = -1 (Operation now in progress)
client 2: connect() = -1 (Operation now in progress)
client 3: connect() = -1 (Operation now in progress)
client 4: connect() = -1 (Operation now in progress)
client 0 after 0.3 s: ESTABLISHED writable: handshake done
client 1 after 0.3 s: ESTABLISHED writable: handshake done
client 2 after 0.3 s: ESTABLISHED writable: handshake done
client 3 after 0.3 s: SYN_SENT    still waiting
client 4 after 0.3 s: SYN_SENT    still waiting
State  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess
LISTEN 3      2          127.0.0.1:32855      0.0.0.0:*          
```

- non-blocking `connect` returns `-1 EINPROGRESS`: the SYN is out
- three handshakes completed although nobody called `accept`: the queue counts as full only when it holds **more** than the backlog
- `ss`: for a listener, **Recv-Q** is the queue (3), **Send-Q** the backlog (2)
- clients 3 and 4 stay in SYN_SENT: their SYNs are dropped, and they retry

---

## Flow control: a reader that does not read

```c flow.c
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
```

---

## Run it

```sh
./flow
```

```output
write #42: -1 Resource temporarily unavailable
accepted by the kernel: 2625024 bytes in 41 writes
server window advertised to client: 15360 bytes
server receive window: 15360, client notsent 2511872 bytes
State Recv-Q Send-Q  Local Address:Port  Peer Address:Port Process
ESTAB 0      2511872     127.0.0.1:49880    127.0.0.1:42407       
ESTAB 113152 0           127.0.0.1:42407    127.0.0.1:49880       
server read 1075712 bytes; client write now = 65536
```

- 41 writes of 64 KiB succeed; write #42 fails with **EAGAIN**: no room left anywhere
- about 2.6 MB was accepted by the kernel, but the server program never read it
- only 113152 bytes sit in the server's receive queue; 2511872 bytes wait **unsent** in the client's send queue
- the server advertises a window of just 15360 bytes, so the sender holds back
- once the server reads about 1 MB, the window opens and the next write takes all 65536 bytes

---

## TIME_WAIT stays with the active closer

```c timewait.c
/* net02: TIME_WAIT stays with whoever closes first. Here the server closes
 * first, then tries to restart on the same port with and without SO_REUSEADDR. */
#include "common.h"

int main(int argc, char **argv) {
    (void)argv;
    setvbuf(stdout, NULL, _IOLBF, 0);
    int reuse = argc > 1;               /* any argument: set SO_REUSEADDR */
    int lfd = listener(0, 16, reuse);
    int PORT = port_of(lfd);
    int c = dial(PORT);
    int s = accept(lfd, NULL, NULL);
    close(s);                           /* server: active close -> TIME_WAIT */
    usleep(50000);
    printf("client: %s\n", state(c));
    close(c);                           /* client: passive close, LAST_ACK, gone */
    close(lfd);                         /* server "exits" */
    usleep(50000);
    ss("-tano state time-wait", PORT);

    printf("restart %s SO_REUSEADDR: ", reuse ? "with" : "without");
    fflush(stdout);
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (reuse) setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof reuse);
    struct sockaddr_in a = loop_addr(PORT);
    if (bind(fd, (struct sockaddr *)&a, sizeof a) < 0) perror("bind");
    else printf("bind ok\n");
    return 0;
}
```

```sh
./timewait
./timewait reuse
```

```output
client: CLOSE_WAIT
Recv-Q Send-Q Local Address:Port  Peer Address:Port Process
0      0          127.0.0.1:33895    127.0.0.1:40784 timer:(timewait,59sec,0)
restart without SO_REUSEADDR: bind: Address already in use
client: CLOSE_WAIT
Recv-Q Send-Q Local Address:Port  Peer Address:Port Process
0      0          127.0.0.1:33037    127.0.0.1:53740 timer:(timewait,59sec,0)
restart with SO_REUSEADDR: bind ok
```

- the server closes first, so the client sits in CLOSE_WAIT and the **server's** port (the local side in `ss`) collects the TIME_WAIT entry
- restarting on that port without `SO_REUSEADDR`: **Address already in use**
- with it on both the old and the new socket: `bind ok`. That is why every server sets it

---

## Unread data turns FIN into RST

```c reset.c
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
```

```sh
./reset
```

```output
client read() = -1, Connection reset by peer
client state: CLOSE
```

The server closed without reading "request", so Linux sent a **reset** instead of a FIN: the client's next `read` fails with **ECONNRESET**. Read the whole request before you close.

---

## Cheat sheet

- TCP numbers every **byte**; ACKs are cumulative; loss is repaired on a timer or after duplicate ACKs
- the three-way handshake exchanges both initial sequence numbers and the options (MSS, SACK, timestamps, window scale)
- **SYN and FIN** each use one sequence number
- the kernel completes handshakes on its own; a full accept queue makes it drop new SYNs
- the receive window protects the receiver, the congestion window (CUBIC here) the network; the sender obeys the smaller
- a blocked write means the peer is not reading: the bytes pile up in the **sender's** buffer
- the active closer ends in **TIME_WAIT** for 60 s on Linux; servers set `SO_REUSEADDR`
- many sockets in CLOSE_WAIT: your program never called `close`
- closing with unread data sends **RST**, and the peer sees "Connection reset by peer"
- `getsockopt(TCP_INFO)` and `ss -tin` show all of this without root

Next: **net03**, UDP and DNS.
