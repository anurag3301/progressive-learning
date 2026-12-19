<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

**gcc** and **strace** on Linux, plus `ss` (from iproute2). Everything runs over loopback on one host, no root needed. These outputs are from a small VPS (2 vCPU Xeon E5-2680 v4, Ubuntu 24.04):

```sh
uname -r
gcc --version | head -1
```

```output
$ uname -r
6.8.0-31-generic

$ gcc --version | head -1
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Three programs: `nodelay.c` (Nagle and delayed ACK), `sockopts.c` (buffers, keepalive) and `reuse.c` (SO_REUSEADDR, SO_REUSEPORT).

---

## nodelay.c: write, write, read

A client sends each request as two small writes and waits for a 1-byte reply; a forked server answers once it has all 20 bytes.

```c nodelay.c
// nodelay.c: a client sends each request as two small writes (a 10-byte header,
// then a 10-byte body) and waits for a 1-byte reply. Over loopback, on one host.
// usage: ./nodelay nagle|nodelay|writev [rounds]
//   nagle    default socket: Nagle's algorithm is on
//   nodelay  setsockopt(TCP_NODELAY, 1) on the client
//   writev   Nagle on, but header and body leave in one writev() call
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/uio.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double now_us(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e6 + t.tv_nsec / 1e3;
}

static void read_full(int fd, char *buf, size_t n) {
    while (n) {
        ssize_t r = read(fd, buf, n);
        if (r <= 0) { perror("read"); exit(1); }
        buf += r;
        n -= r;
    }
}

int main(int argc, char **argv) {
    const char *mode = argc > 1 ? argv[1] : "nagle";
    int rounds = argc > 2 ? atoi(argv[2]) : 20;

    int ls = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t al = sizeof a;
    bind(ls, (struct sockaddr *)&a, al);          // port 0: the kernel picks one
    listen(ls, 1);
    getsockname(ls, (struct sockaddr *)&a, &al);

    if (fork() == 0) {                             // server: read 20 bytes, reply 1
        int c = accept(ls, NULL, NULL);
        char req[20];
        for (int i = 0; i < rounds; i++) {
            read_full(c, req, sizeof req);
            if (write(c, "k", 1) != 1) _exit(1);
        }
        _exit(0);
    }

    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (strcmp(mode, "nodelay") == 0) {
        int one = 1;
        setsockopt(s, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
    }
    connect(s, (struct sockaddr *)&a, al);

    char hdr[10] = "HEADER...", body[10] = "BODY.....", rep;
    double total = 0, worst = 0;
    for (int i = 0; i < rounds; i++) {
        double t0 = now_us();
        if (strcmp(mode, "writev") == 0) {
            struct iovec v[2] = {{hdr, 10}, {body, 10}};
            if (writev(s, v, 2) != 20) return 1;
        } else {
            if (write(s, hdr, 10) != 10) return 1;    // two small writes
            if (write(s, body, 10) != 10) return 1;
        }
        read_full(s, &rep, 1);
        double dt = now_us() - t0;
        total += dt;
        if (dt > worst) worst = dt;
        if (i < 4 || i == rounds - 1)
            printf("  round %2d: %8.1f us\n", i, dt);
    }
    printf("%-8s %d rounds: average %.1f us, worst %.1f us\n", mode, rounds, total / rounds, worst);
    close(s);
    wait(NULL);
    return 0;
}
```

---

## Default socket: Nagle on

```sh
gcc -O2 -Wall -o nodelay nodelay.c
./nodelay nagle 20
```

```output
$ ./nodelay nagle 20
  round  0:    193.5 us
  round  1:  41070.8 us
  round  2:  40851.7 us
  round  3:  41041.4 us
  round 19:  41114.4 us
nagle    20 rounds: average 39018.9 us, worst 41817.9 us
```

- Round 0 is fast; every later round takes about 41 ms (measured on a small VPS, over loopback).
- Nagle holds the body until the header is ACKed; the server delays that ACK (Linux: at least 40 ms) because it has no reply yet.

---

## Where the time goes

```sh
strace -T -e trace=write,read ./nodelay nagle 3 2>&1 | grep -E '^(write|read)\(4'
```

```output
write(4, "HEADER...\0", 10)             = 10 <0.000064>
write(4, "BODY.....\0", 10)             = 10 <0.000049>
read(4, "k", 1)                         = 1 <0.000016>
write(4, "HEADER...\0", 10)             = 10 <0.000041>
write(4, "BODY.....\0", 10)             = 10 <0.000017>
read(4, "k", 1)                         = 1 <0.040776>
write(4, "HEADER...\0", 10)             = 10 <0.000124>
write(4, "BODY.....\0", 10)             = 10 <0.000050>
read(4, "k", 1)                         = 1 <0.040486>
```

- `-T` prints the time spent inside each call. The writes return in microseconds; the `read` of the reply waits about 0.04 s.
- No function is slow: the process waits for the delayed-ACK timer in the kernel.

---

## The two fixes

```sh
./nodelay nodelay 20
./nodelay writev 20
```

```output
$ ./nodelay nodelay 20
  round  0:    329.9 us
  round  1:     77.2 us
  round  2:     39.8 us
  round  3:     46.2 us
  round 19:     67.1 us
nodelay  20 rounds: average 98.5 us, worst 329.9 us

$ ./nodelay writev 20
  round  0:    161.1 us
  round  1:     46.2 us
  round  2:     28.1 us
  round  3:     25.6 us
  round 19:    111.4 us
writev   20 rounds: average 40.1 us, worst 161.1 us
```

- `TCP_NODELAY` turns Nagle off: the average drops from about 39 ms to under 0.1 ms here.
- Sending the request in one `writev` is faster still: one syscall, one segment, nothing waits.
- Timings vary from run to run (measured on a small VPS); the ratio is the point.

---

## sockopts.c: buffers and keepalive

```c sockopts.c
// sockopts.c: what the kernel does with buffer-size and keepalive options.
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <stdio.h>
#include <sys/socket.h>

static int get(int s, int level, int opt) {
    int v = -1;
    socklen_t l = sizeof v;
    getsockopt(s, level, opt, &v, &l);
    return v;
}

static void set(int s, int level, int opt, int v) {
    if (setsockopt(s, level, opt, &v, sizeof v) != 0)
        perror("setsockopt");
}

int main(void) {
    int s = socket(AF_INET, SOCK_STREAM, 0);
    printf("new TCP socket: SO_RCVBUF %d, SO_SNDBUF %d, TCP_NODELAY %d\n",
           get(s, SOL_SOCKET, SO_RCVBUF), get(s, SOL_SOCKET, SO_SNDBUF),
           get(s, IPPROTO_TCP, TCP_NODELAY));

    int asks[] = {1000, 65536, 1000000};
    for (int i = 0; i < 3; i++) {
        set(s, SOL_SOCKET, SO_RCVBUF, asks[i]);
        printf("asked SO_RCVBUF %7d -> got %7d\n", asks[i], get(s, SOL_SOCKET, SO_RCVBUF));
    }

    printf("SO_KEEPALIVE %d (off by default)\n", get(s, SOL_SOCKET, SO_KEEPALIVE));
    set(s, SOL_SOCKET, SO_KEEPALIVE, 1);
    printf("keepalive on: idle %d s, interval %d s, probes %d\n",
           get(s, IPPROTO_TCP, TCP_KEEPIDLE), get(s, IPPROTO_TCP, TCP_KEEPINTVL),
           get(s, IPPROTO_TCP, TCP_KEEPCNT));
    set(s, IPPROTO_TCP, TCP_KEEPIDLE, 30);
    set(s, IPPROTO_TCP, TCP_KEEPINTVL, 5);
    set(s, IPPROTO_TCP, TCP_KEEPCNT, 3);
    printf("tuned:        idle %d s, interval %d s, probes %d\n",
           get(s, IPPROTO_TCP, TCP_KEEPIDLE), get(s, IPPROTO_TCP, TCP_KEEPINTVL),
           get(s, IPPROTO_TCP, TCP_KEEPCNT));
    return 0;
}
```

---

## Buffer sizes are adjusted

```sh
gcc -O2 -Wall -o sockopts sockopts.c
./sockopts
```

```output
new TCP socket: SO_RCVBUF 131072, SO_SNDBUF 16384, TCP_NODELAY 0
asked SO_RCVBUF    1000 -> got    2304
asked SO_RCVBUF   65536 -> got  131072
asked SO_RCVBUF 1000000 -> got  425984
SO_KEEPALIVE 0 (off by default)
keepalive on: idle 7200 s, interval 75 s, probes 9
tuned:        idle 30 s, interval 5 s, probes 3
```

- The kernel doubles the requested size (socket(7): room for bookkeeping), enforces a minimum, and caps it at `rmem_max` (doubled).
- Keepalive is off by default; when on, the timers start from the sysctls below.

---

## Where the defaults come from

```sh
cd /proc/sys/net && grep -H . core/rmem_default core/rmem_max core/wmem_max ipv4/tcp_rmem ipv4/tcp_wmem
cd /proc/sys/net && grep -H . ipv4/tcp_keepalive_time ipv4/tcp_keepalive_intvl ipv4/tcp_keepalive_probes
```

```output
core/rmem_default:212992
core/rmem_max:212992
core/wmem_max:212992
ipv4/tcp_rmem:4096	131072	4416320
ipv4/tcp_wmem:4096	16384	4194304
```
```output
ipv4/tcp_keepalive_time:7200
ipv4/tcp_keepalive_intvl:75
ipv4/tcp_keepalive_probes:9
```

- `tcp_rmem` is min, default, max: a new TCP socket gets the middle value; auto-tuning can grow it up to the max.
- Setting `SO_RCVBUF` yourself fixes the size (auto-tuning no longer grows it) and is capped by `rmem_max`.
- Keepalive defaults: 7200 s idle, then 9 probes 75 s apart, over two hours in total.

---

## reuse.c: restarts and shared ports

```c reuse.c
// reuse.c: SO_REUSEADDR vs SO_REUSEPORT, on loopback.
// usage: ./reuse restart 0|1   a server restart while its old connection is in TIME_WAIT;
//                              1 = the first server also set SO_REUSEADDR
//        ./reuse port          two listeners on one port
#include <errno.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static const char *name(int opt) {
    return opt == SO_REUSEADDR ? "SO_REUSEADDR" : opt == SO_REUSEPORT ? "SO_REUSEPORT" : "(no option)";
}

// Listen on 127.0.0.1:*port (0 = any free port, written back). Returns the fd or -1.
static int try_listen(int *port, int opt) {
    int s = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    if (opt)
        setsockopt(s, SOL_SOCKET, opt, &one, sizeof one);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(*port),
                            .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t al = sizeof a;
    if (bind(s, (struct sockaddr *)&a, al) != 0 || listen(s, 8) != 0) {
        printf("  listen %-13s -> %s\n", name(opt), strerror(errno));
        close(s);
        return -1;
    }
    getsockname(s, (struct sockaddr *)&a, &al);
    *port = ntohs(a.sin_port);
    printf("  listen %-13s -> ok\n", name(opt));
    return s;
}

int main(int argc, char **argv) {
    int port = 0;
    if (argc > 2 && strcmp(argv[1], "restart") == 0) {
        int first = atoi(argv[2]) ? SO_REUSEADDR : 0;
        printf("first server:\n");
        int ls = try_listen(&port, first);
        int c = socket(AF_INET, SOCK_STREAM, 0);
        struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(port),
                                .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
        connect(c, (struct sockaddr *)&a, sizeof a);
        int conn = accept(ls, NULL, NULL);
        close(conn);                 // the server closes the connection first ...
        close(ls);                   // ... and exits
        usleep(100000);
        close(c);                    // the client closes too
        usleep(100000);
        char cmd[96];
        snprintf(cmd, sizeof cmd, "ss -tan state time-wait '( sport = :%d )'", port);
        fflush(stdout);
        if (system(cmd) != 0)
            return 1;
        printf("restarted server, same port:\n");
        try_listen(&port, 0);
        try_listen(&port, SO_REUSEADDR);
    } else {
        int a = try_listen(&port, 0);
        try_listen(&port, 0);
        close(a);
        port = 0;
        try_listen(&port, SO_REUSEPORT);
        try_listen(&port, SO_REUSEPORT);
    }
    return 0;
}
```

---

## A restart over TIME_WAIT

```sh
gcc -O2 -Wall -o reuse reuse.c
./reuse restart 0
./reuse restart 1
```

```output
$ ./reuse restart 0
first server:
  listen (no option)   -> ok
Recv-Q Send-Q Local Address:Port  Peer Address:Port Process
0      0          127.0.0.1:43877    127.0.0.1:54290       
restarted server, same port:
  listen (no option)   -> Address already in use
  listen SO_REUSEADDR  -> Address already in use

$ ./reuse restart 1
first server:
  listen SO_REUSEADDR  -> ok
Recv-Q Send-Q Local Address:Port  Peer Address:Port Process
0      0          127.0.0.1:33129    127.0.0.1:35322       
restarted server, same port:
  listen (no option)   -> Address already in use
  listen SO_REUSEADDR  -> ok
```

- The server closed first, so its port has a connection in TIME_WAIT (`ss` shows it).
- With option 0 the first server did not set `SO_REUSEADDR`, so even the restarted server's `SO_REUSEADDR` fails.
- socket(7): the option must be set in both the earlier and the later program. Set it on every listening socket, before `bind`.

---

## SO_REUSEPORT: two listeners

```sh
./reuse port
```

```output
  listen (no option)   -> ok
  listen (no option)   -> Address already in use
  listen SO_REUSEPORT  -> ok
  listen SO_REUSEPORT  -> ok
```

- Without options the second listener fails; with `SO_REUSEPORT` on both (before `bind`), both listen.
- The kernel spreads incoming connections across them (Linux 3.9+); all must have the same effective UID.

---

## System-wide settings

```sh
cd /proc/sys/net && grep -H . core/somaxconn ipv4/tcp_max_syn_backlog ipv4/ip_local_port_range ipv4/tcp_fin_timeout
```

```output
core/somaxconn:4096
ipv4/tcp_max_syn_backlog:128
ipv4/ip_local_port_range:32768	60999
ipv4/tcp_fin_timeout:60
```

- `listen()` backlogs above `somaxconn` are silently capped (listen(2)).
- The port range gives about 28 000 ephemeral ports per destination address and port.
- `tcp_fin_timeout` limits FIN_WAIT2; it is not the TIME_WAIT length.

---

## Cheat sheet

- Read every option back with `getsockopt`: the kernel may adjust it.
- Write a message once (`writev` or your own buffer); add `TCP_NODELAY` for latency-sensitive protocols.
- Write, write, read with Nagle on: about 40 ms per request on Linux.
- `SO_RCVBUF`/`SO_SNDBUF` are doubled, capped by `rmem_max`/`wmem_max`, and stop auto-tuning. Usually leave them alone.
- `SO_REUSEADDR` on every listening socket, before `bind`.
- `SO_REUSEPORT` to give each worker its own listener on one port.
- Keepalive: `SO_KEEPALIVE` plus `TCP_KEEPIDLE`, `TCP_KEEPINTVL`, `TCP_KEEPCNT`, or heartbeats.

Next: **net09_zero_copy**, zero-copy I/O.
