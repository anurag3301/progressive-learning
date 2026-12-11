<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `gcc`, `ss` (iproute2) and `strace`. These outputs are from **gcc 13.3** on Ubuntu 24.04 (under WSL2). Everything stays on the loopback interface; nothing needs root.

```sh
gcc --version | head -1
```

```output
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Put the four `.c` files from the next slides in one folder and build them all:

```sh
CC="gcc -O2 -Wall -Wextra"
$CC echo_server.c -o echo_server && $CC echo_client.c -o echo_client
$CC byteorder.c -o byteorder && $CC resolve.c -o resolve
```

Port numbers, PIDs and ephemeral ports will differ on your machine.

---

## Network byte order

```c byteorder.c
// byteorder.c: host vs network byte order (net01).
#include <arpa/inet.h>
#include <stdint.h>
#include <stdio.h>

static void dump(const char *what, const void *p, int n) {
    const unsigned char *b = p;
    printf("%-28s", what);
    for (int i = 0; i < n; ++i) printf(" %02x", b[i]);
    printf("\n");
}

int main(void) {
    uint16_t port = 5555;                       // 0x15b3
    uint16_t net = htons(port);
    printf("5555 = 0x%04x\n", port);
    dump("port in memory (host order):", &port, 2);
    dump("htons(5555) in memory:", &net, 2);
    struct in_addr a;
    inet_pton(AF_INET, "127.0.0.1", &a);
    dump("inet_pton(\"127.0.0.1\"):", &a, 4);
    printf("ntohs(htons(5555)) = %u\n", ntohs(net));
    return 0;
}
```

```sh
./byteorder
```

```output
5555 = 0x15b3
port in memory (host order): b3 15
htons(5555) in memory:       15 b3
inet_pton("127.0.0.1"):      7f 00 00 01
ntohs(htons(5555)) = 5555
```

- x86 is little endian: 5555 (`0x15b3`) sits in memory as `b3 15`
- `htons` swaps it to big endian, the order protocol headers use
- `inet_pton` already returns network order: `7f 00 00 01`

---

## From a name to socket addresses

```c resolve.c
// resolve.c: getaddrinfo() turns a name and a service into socket addresses (net01).
#include <arpa/inet.h>
#include <netdb.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>

int main(int argc, char **argv) {
    const char *host = argc > 1 ? argv[1] : "localhost";
    struct addrinfo hints = {0}, *res;
    hints.ai_family = AF_UNSPEC;        // IPv4 or IPv6
    hints.ai_socktype = SOCK_STREAM;    // TCP
    int rc = getaddrinfo(host, "5555", &hints, &res);
    if (rc != 0) { printf("getaddrinfo: %s\n", gai_strerror(rc)); return 1; }
    for (struct addrinfo *p = res; p; p = p->ai_next) {
        char ip[INET6_ADDRSTRLEN];
        int port;
        if (p->ai_family == AF_INET) {
            struct sockaddr_in *s = (struct sockaddr_in *)p->ai_addr;
            inet_ntop(AF_INET, &s->sin_addr, ip, sizeof ip);
            port = ntohs(s->sin_port);
        } else {
            struct sockaddr_in6 *s = (struct sockaddr_in6 *)p->ai_addr;
            inet_ntop(AF_INET6, &s->sin6_addr, ip, sizeof ip);
            port = ntohs(s->sin6_port);
        }
        printf("%s -> %s  %s port %d  (addrlen %u)\n", host,
               p->ai_family == AF_INET ? "AF_INET " : "AF_INET6", ip, port,
               (unsigned)p->ai_addrlen);
    }
    freeaddrinfo(res);
    return 0;
}
```

```sh
./resolve localhost
cat /proc/sys/net/ipv4/ip_local_port_range /proc/sys/net/core/somaxconn /proc/sys/net/ipv4/ip_unprivileged_port_start
```

```output
localhost -> AF_INET   127.0.0.1 port 5555  (addrlen 16)
32768	60999
4096
1024
```

- here `localhost` gave one IPv4 address; other machines may also return `::1`, so loop over the results
- the kernel picks client ports from **32768 to 60999**
- `listen` backlogs are capped at **somaxconn**, 4096
- ports below **1024** are privileged

---

## The echo server

```c echo_server.c
// echo_server.c: a minimal iterative TCP echo server (net01).
// usage: ./echo_server [port] [clients] [slow]
#include <arpa/inet.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int port = argc > 1 ? atoi(argv[1]) : 5555;
    int clients = argc > 2 ? atoi(argv[2]) : 1;     // serve N clients, then exit
    int slow = argc > 3;                            // wait before the first read
    setvbuf(stdout, NULL, _IOLBF, 0);

    int lfd = socket(AF_INET, SOCK_STREAM, 0);      // 1. an endpoint: IPv4, TCP
    if (lfd < 0) { perror("socket"); return 1; }
    int one = 1;
    setsockopt(lfd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);

    struct sockaddr_in addr = {0};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);                    // network byte order
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);  // 127.0.0.1 only
    if (bind(lfd, (struct sockaddr *)&addr, sizeof addr) < 0) {   // 2. a name
        perror("bind");
        return 1;
    }
    if (listen(lfd, 16) < 0) { perror("listen"); return 1; }      // 3. passive
    printf("server: listening on 127.0.0.1:%d (fd %d)\n", port, lfd);

    for (int i = 0; i < clients; ++i) {
        struct sockaddr_in peer;
        socklen_t len = sizeof peer;
        int cfd = accept(lfd, (struct sockaddr *)&peer, &len);     // 4. a connection
        if (cfd < 0) { perror("accept"); continue; }
        char ip[INET_ADDRSTRLEN];
        inet_ntop(AF_INET, &peer.sin_addr, ip, sizeof ip);
        printf("server: accepted %s:%d as fd %d\n", ip, ntohs(peer.sin_port), cfd);
        if (slow) usleep(300000);
        char buf[4096];
        ssize_t n;
        while ((n = read(cfd, buf, sizeof buf)) > 0) {
            printf("server: read %zd bytes\n", n);
            if (write(cfd, buf, n) != n)   // a real server loops on partial writes
                perror("write");
        }
        printf("server: read returned %zd, closing fd %d\n", n, cfd);
        close(cfd);
    }
    close(lfd);
    return 0;
}
```

---

## The echo client

```c echo_client.c
// echo_client.c: connect, send each argument with its own write(), read the echo.
// usage: ./echo_client port msg...      (HOLD=1 waits 1 s before sending)
#include <arpa/inet.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int port = argc > 1 ? atoi(argv[1]) : 5555;
    setvbuf(stdout, NULL, _IOLBF, 0);

    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) { perror("socket"); return 1; }
    struct sockaddr_in addr = {0};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);
    inet_pton(AF_INET, "127.0.0.1", &addr.sin_addr);
    if (connect(fd, (struct sockaddr *)&addr, sizeof addr) < 0) {  // handshake
        perror("connect");
        return 1;
    }
    struct sockaddr_in me;
    socklen_t len = sizeof me;
    getsockname(fd, (struct sockaddr *)&me, &len);   // the port the kernel picked
    printf("client: connected from 127.0.0.1:%d\n", ntohs(me.sin_port));
    if (getenv("HOLD")) sleep(1);

    for (int i = 2; i < argc; ++i)
        if (write(fd, argv[i], strlen(argv[i])) < 0)  // one write() per argument
            perror("write");
    shutdown(fd, SHUT_WR);                            // "I am done sending"

    char buf[4096];
    ssize_t n;
    size_t total = 0;
    while ((n = read(fd, buf, sizeof buf)) > 0) {
        printf("client: got %zd bytes: \"%.*s\"\n", n, (int)n, buf);
        total += n;
    }
    printf("client: EOF after %zu bytes\n", total);
    close(fd);
    return 0;
}
```

`connect` does the handshake; the client never calls `bind`, so `getsockname` shows the port the kernel picked. `shutdown(SHUT_WR)` sends end of file but keeps reading.

---

## One server, two clients

```sh
./echo_server 5555 2 & sleep 0.3
./echo_client 5555 "hello, " "socket"
./echo_client 5555 "second client"
wait
```

```output
server: listening on 127.0.0.1:5555 (fd 3)
client: connected from 127.0.0.1:48470
server: accepted 127.0.0.1:48470 as fd 4
server: read 13 bytes
server: read returned 0, closing fd 4
client: got 13 bytes: "hello, socket"
client: EOF after 13 bytes
server: accepted 127.0.0.1:48482 as fd 4
client: connected from 127.0.0.1:48482
server: read 13 bytes
client: got 13 bytes: "second client"
server: read returned 0, closing fd 4
client: EOF after 13 bytes
```

- the client's ephemeral port appears on both sides: `connected from` and `accepted`
- the listening socket is fd 3; each connection gets a **new** fd, 4 (the lowest free number, reused)
- two client writes, but **one** 13-byte read on the server
- `read` returning 0 is end of file: the client's `shutdown`
- server and client lines interleave differently from run to run

---

## The sockets as the kernel sees them

The client holds its connection open for a second (`HOLD=1`) so we can look.

```sh
./echo_server 5556 1 & sleep 0.3
HOLD=1 ./echo_client 5556 "hi" & sleep 0.4
ss -tan '( sport = :5556 or dport = :5556 )'
wait
```

```output
server: listening on 127.0.0.1:5556 (fd 3)
client: connected from 127.0.0.1:38670
server: accepted 127.0.0.1:38670 as fd 4
State  Recv-Q Send-Q Local Address:Port  Peer Address:Port Process
LISTEN 0      16         127.0.0.1:5556       0.0.0.0:*           
ESTAB  0      0          127.0.0.1:5556     127.0.0.1:38670       
ESTAB  0      0          127.0.0.1:38670    127.0.0.1:5556        
server: read 2 bytes
client: got 2 bytes: "hi"
server: read returned 0, closing fd 4
client: EOF after 2 bytes
```

- `LISTEN` on 127.0.0.1:5556 with no peer; for a listening socket, **Send-Q** shows the backlog, 16
- two `ESTAB` lines: the server's end and the client's end, the same four numbers mirrored

---

## The server's system calls

```sh
strace -o server.strace -e trace=socket,setsockopt,bind,listen,accept,read,write,close ./echo_server 5557 1 > /dev/null & sleep 0.5
strace -o client.strace -e trace=socket,connect,getsockname,write,shutdown,read,close ./echo_client 5557 "ping" > /dev/null
wait
sed -n '/socket(/,$p' server.strace | grep -v 'write(1,'
```

```output
socket(AF_INET, SOCK_STREAM, IPPROTO_IP) = 3
setsockopt(3, SOL_SOCKET, SO_REUSEADDR, [1], 4) = 0
bind(3, {sa_family=AF_INET, sin_port=htons(5557), sin_addr=inet_addr("127.0.0.1")}, 16) = 0
listen(3, 16)                           = 0
accept(3, {sa_family=AF_INET, sin_port=htons(35074), sin_addr=inet_addr("127.0.0.1")}, [16]) = 4
read(4, "ping", 4096)                   = 4
write(4, "ping", 4)                     = 4
read(4, "", 4096)                       = 0
close(4)                                = 0
close(3)                                = 0
+++ exited with 0 +++
```

- `IPPROTO_IP` is just strace's name for protocol 0
- `htons(5557)`: strace knows the port is stored in network order
- `accept` returns **4**, with the client's address filled in; `read` of 0 is end of file

---

## The client's system calls

```sh
sed -n '/socket(/,$p' client.strace | grep -v 'write(1,'
```

```output
socket(AF_INET, SOCK_STREAM, IPPROTO_IP) = 3
connect(3, {sa_family=AF_INET, sin_port=htons(5557), sin_addr=inet_addr("127.0.0.1")}, 16) = 0
getsockname(3, {sa_family=AF_INET, sin_port=htons(35074), sin_addr=inet_addr("127.0.0.1")}, [16]) = 0
write(3, "ping", 4)                     = 4
shutdown(3, SHUT_WR)                    = 0
read(3, "ping", 4096)                   = 4
read(3, "", 4096)                       = 0
close(3)                                = 0
+++ exited with 0 +++
```

- `connect` returns 0: the handshake is done
- `getsockname` shows the same ephemeral port that the server's `accept` saw
- the whole conversation is a handful of system calls; handshake, segments and ACKs happen in the kernel

---

## A byte stream, not messages

The server waits 300 ms (`slow`) before its first read; the client makes three writes.

```sh
./echo_server 5558 1 slow & sleep 0.3
./echo_client 5558 "one " "two " "three"
wait
```

```output
server: listening on 127.0.0.1:5558 (fd 3)
server: accepted 127.0.0.1:35864 as fd 4
client: connected from 127.0.0.1:35864
server: read 13 bytes
server: read returned 0, closing fd 4
client: got 13 bytes: "one two three"
client: EOF after 13 bytes
```

Three writes, **one** 13-byte read: the boundaries are gone. Every protocol on TCP needs its own framing (a length prefix or a delimiter), and every `read`/`write` belongs in a loop.

---

## Breaking things on purpose

```sh
./echo_client 5559 "nobody home"
./echo_server 5560 1 & sleep 0.3
./echo_server 5560 1
./echo_client 5560 "x" > /dev/null
wait
./echo_server 80 1
```

```output
connect: Connection refused
server: listening on 127.0.0.1:5560 (fd 3)
bind: Address already in use
server: accepted 127.0.0.1:59572 as fd 4
server: read 1 bytes
server: read returned 0, closing fd 4
bind: Permission denied
```

- nobody listens on 5559: the kernel answers with a reset, `connect` reports **Connection refused**
- a second listener on 5560: **Address already in use**, even with `SO_REUSEADDR`
- port 80 as a normal user: **Permission denied** (needs root or `CAP_NET_BIND_SERVICE`)

---

## Cheat sheet

- the IP address picks the host, the port picks the socket; four numbers identify a TCP connection
- server: `socket`, `bind`, `listen`, `accept`; client: `socket`, `connect`; then `read`, `write`, `close`
- `accept` returns a **new** fd per connection; the listening socket only collects them, up to the backlog
- convert ports and addresses with `htons`/`htonl`/`inet_pton`; use `getaddrinfo` for names
- the kernel picks the client's ephemeral port; `getsockname` tells you which
- TCP is a byte stream: no message boundaries, so frame your data and loop on reads and writes
- `read` returning 0 means the peer closed (or did `shutdown(SHUT_WR)`)
- set `SO_REUSEADDR` on servers; bind to loopback unless the service should be reachable from the network
- check every return value; `errno` says why

Next: **net02**, TCP in depth.
