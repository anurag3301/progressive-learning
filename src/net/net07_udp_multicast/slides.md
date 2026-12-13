<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

Linux, GCC and `iproute2`; no root. These outputs are from a small VPS (Ubuntu 24.04, kernel 6.8, GCC 13.3). Everything runs over the loopback interface `lo`, so nothing leaves the machine.

```sh
gcc --version | head -1
uname -r
```

```output
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

```output
6.8.0-31-generic
```

---

## The program: mcast.c

One file with every mode: receive a group, send to a group, broadcast, and the limits.

```c mcast.c
// mcast.c: UDP multicast and broadcast on one host, over the loopback interface.
//   mcast defaults                         print the multicast socket defaults
//   mcast recv NAME GROUP PORT [any|group] [all=0|1]
//                                          join GROUP on lo, print what arrives for 2 s
//   mcast send GROUP PORT N [loop=0|1]     send N datagrams to GROUP:PORT out of lo
//   mcast bsend ADDR PORT [SO_BROADCAST=0|1]  send one datagram to a broadcast address
//   mcast brecv NAME PORT                  bind 0.0.0.0:PORT, print what arrives for 2 s
//   mcast many                             join groups on one socket until it fails
// Everything stays on lo (127.0.0.1), so nothing leaves the machine.
#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

#define LO "127.0.0.1"

static void die(const char *what) {
    perror(what);
    exit(1);
}

static int udp_socket(void) {
    int s = socket(AF_INET, SOCK_DGRAM, 0);
    if (s < 0)
        die("socket");
    return s;
}

static void defaults(void) {
    int s = udp_socket();
    int ttl, loop, all;
    socklen_t n = sizeof ttl;
    getsockopt(s, IPPROTO_IP, IP_MULTICAST_TTL, &ttl, &n);
    n = sizeof loop;
    getsockopt(s, IPPROTO_IP, IP_MULTICAST_LOOP, &loop, &n);
    n = sizeof all;
    getsockopt(s, IPPROTO_IP, IP_MULTICAST_ALL, &all, &n);
    printf("IP_MULTICAST_TTL  = %d\n", ttl);
    printf("IP_MULTICAST_LOOP = %d\n", loop);
    printf("IP_MULTICAST_ALL  = %d\n", all);
    close(s);
}

// Print every datagram that arrives within 2 seconds.
static void listen_loop(int s, const char *name) {
    struct timeval tv = {.tv_sec = 2};
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
    char buf[512];
    int got = 0;
    for (;;) {
        struct sockaddr_in from;
        socklen_t fl = sizeof from;
        ssize_t n = recvfrom(s, buf, sizeof buf - 1, 0, (struct sockaddr *)&from, &fl);
        if (n < 0)
            break; // timeout
        buf[n] = '\0';
        printf("%s got \"%s\" from %s:%d\n", name, buf, inet_ntoa(from.sin_addr), ntohs(from.sin_port));
        got++;
    }
    printf("%s: %d datagram(s)\n", name, got);
}

static void recv_group(const char *name, const char *group, int port, const char *bindto, int all) {
    int s = udp_socket();
    int one = 1;
    // several receivers on one host share the port
    if (setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one) < 0)
        die("SO_REUSEADDR");
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(port)};
    a.sin_addr.s_addr = strcmp(bindto, "group") == 0 ? inet_addr(group) : htonl(INADDR_ANY);
    if (bind(s, (struct sockaddr *)&a, sizeof a) < 0)
        die("bind");
    // join the group on the loopback interface
    struct ip_mreqn mr = {0};
    mr.imr_multiaddr.s_addr = inet_addr(group);
    mr.imr_address.s_addr = inet_addr(LO);
    if (setsockopt(s, IPPROTO_IP, IP_ADD_MEMBERSHIP, &mr, sizeof mr) < 0)
        die("IP_ADD_MEMBERSHIP");
    if (setsockopt(s, IPPROTO_IP, IP_MULTICAST_ALL, &all, sizeof all) < 0)
        die("IP_MULTICAST_ALL");
    listen_loop(s, name);
    close(s); // closing the socket also leaves the group
}

static void send_group(const char *group, int port, int count, int loop) {
    int s = udp_socket();
    struct in_addr lo = {.s_addr = inet_addr(LO)};
    if (setsockopt(s, IPPROTO_IP, IP_MULTICAST_IF, &lo, sizeof lo) < 0) // send out of lo
        die("IP_MULTICAST_IF");
    if (setsockopt(s, IPPROTO_IP, IP_MULTICAST_LOOP, &loop, sizeof loop) < 0)
        die("IP_MULTICAST_LOOP");
    struct sockaddr_in to = {.sin_family = AF_INET, .sin_port = htons(port)};
    to.sin_addr.s_addr = inet_addr(group);
    for (int i = 1; i <= count; i++) {
        char msg[64];
        snprintf(msg, sizeof msg, "tick %d to %s", i, group);
        if (sendto(s, msg, strlen(msg), 0, (struct sockaddr *)&to, sizeof to) < 0)
            die("sendto");
    }
    printf("sent %d datagram(s) to %s:%d (loop=%d)\n", count, group, port, loop);
    close(s);
}

static void send_broadcast(const char *addr, int port, int allow) {
    int s = udp_socket();
    if (allow && setsockopt(s, SOL_SOCKET, SO_BROADCAST, &allow, sizeof allow) < 0)
        die("SO_BROADCAST");
    struct sockaddr_in to = {.sin_family = AF_INET, .sin_port = htons(port)};
    to.sin_addr.s_addr = inet_addr(addr);
    const char *msg = "hello, everyone";
    if (sendto(s, msg, strlen(msg), 0, (struct sockaddr *)&to, sizeof to) < 0)
        printf("sendto %s: %s (errno %d)\n", addr, strerror(errno), errno);
    else
        printf("sent \"%s\" to %s:%d\n", msg, addr, port);
    close(s);
}

static void recv_any(const char *name, int port) {
    int s = udp_socket();
    int one = 1;
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(port)};
    a.sin_addr.s_addr = htonl(INADDR_ANY);
    if (bind(s, (struct sockaddr *)&a, sizeof a) < 0)
        die("bind");
    listen_loop(s, name);
    close(s);
}

// Join 239.9.0.1, 239.9.0.2, ... on one socket until the kernel refuses.
static void many(void) {
    int s = udp_socket();
    for (int i = 1; i <= 100; i++) {
        char g[32];
        snprintf(g, sizeof g, "239.9.0.%d", i);
        struct ip_mreqn mr = {0};
        mr.imr_multiaddr.s_addr = inet_addr(g);
        mr.imr_address.s_addr = inet_addr(LO);
        if (setsockopt(s, IPPROTO_IP, IP_ADD_MEMBERSHIP, &mr, sizeof mr) < 0) {
            printf("join #%d (%s): %s\n", i, g, strerror(errno));
            break;
        }
    }
    close(s);
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IOLBF, 0); // one line at a time, even into a pipe
    if (argc >= 2 && strcmp(argv[1], "defaults") == 0)
        defaults();
    else if (argc >= 2 && strcmp(argv[1], "many") == 0)
        many();
    else if (argc >= 5 && strcmp(argv[1], "recv") == 0)
        recv_group(argv[2], argv[3], atoi(argv[4]), argc > 5 ? argv[5] : "any", argc > 6 ? atoi(argv[6]) : 1);
    else if (argc >= 5 && strcmp(argv[1], "send") == 0)
        send_group(argv[2], atoi(argv[3]), atoi(argv[4]), argc > 5 ? atoi(argv[5]) : 1);
    else if (argc >= 4 && strcmp(argv[1], "bsend") == 0)
        send_broadcast(argv[2], atoi(argv[3]), argc > 4 ? atoi(argv[4]) : 1);
    else if (argc >= 4 && strcmp(argv[1], "brecv") == 0)
        recv_any(argv[2], atoi(argv[3]));
    else {
        fprintf(stderr, "usage: see the comment at the top of mcast.c\n");
        return 2;
    }
    return 0;
}
```

```sh
gcc -O2 -Wall mcast.c -o mcast
```

---

## Socket defaults

What a fresh UDP socket starts with.

```sh
./mcast defaults
```

```output
IP_MULTICAST_TTL  = 1
IP_MULTICAST_LOOP = 1
IP_MULTICAST_ALL  = 1
```

- `IP_MULTICAST_TTL` 1: multicast stays on the local link unless you raise it.
- `IP_MULTICAST_LOOP` 1: your own host hears what it sends.
- `IP_MULTICAST_ALL` 1: see the two-groups slide.

---

## One sender, two receivers

Two receivers join 239.1.2.3 on `lo`; one sender sends three datagrams.

```sh
./mcast recv A 239.1.2.3 5007 & ./mcast recv B 239.1.2.3 5007 & sleep 0.3; ./mcast send 239.1.2.3 5007 3; wait
```

```output
sent 3 datagram(s) to 239.1.2.3:5007 (loop=1)
A got "tick 1 to 239.1.2.3" from 127.0.0.1:52704
A got "tick 2 to 239.1.2.3" from 127.0.0.1:52704
A got "tick 3 to 239.1.2.3" from 127.0.0.1:52704
B got "tick 1 to 239.1.2.3" from 127.0.0.1:52704
B got "tick 2 to 239.1.2.3" from 127.0.0.1:52704
B got "tick 3 to 239.1.2.3" from 127.0.0.1:52704
A: 3 datagram(s)
B: 3 datagram(s)
```

- One `sendto` per datagram, one copy delivered to each joined socket.
- Background processes print in any order; your interleaving may differ.

---

## What the kernel records

Memberships while receivers are running, the IGMP table, and the per-socket limit.

```sh
./mcast recv A 239.1.2.3 5007 >/dev/null & ./mcast recv B 239.1.2.3 5007 >/dev/null & sleep 0.3; ip maddr show dev lo; wait
./mcast recv A 239.1.2.3 5007 >/dev/null & sleep 0.3; awk '/^[0-9]/ { p = ($2 == "lo") } p' /proc/net/igmp; wait
sysctl net.ipv4.igmp_max_memberships net.ipv4.conf.all.force_igmp_version
./mcast many
```

```output
1:	lo
	inet  239.1.2.3 users 2
	inet  224.0.0.1
	inet6 ff02::1
	inet6 ff01::1
```

```output
1	lo        :     2      V3
				030201EF     1 0:00000000		0
				010000E0     1 0:00000000		0
```

```output
net.ipv4.igmp_max_memberships = 20
net.ipv4.conf.all.force_igmp_version = 0
```

```output
join #21 (239.9.0.21): No buffer space available
```

- `users 2`: two sockets, one membership of `lo`. 224.0.0.1 (all systems) is always joined.
- `/proc/net/igmp` prints the group in hex, bytes reversed: `030201EF` is 239.1.2.3; `V3` is the IGMP version.
- Join 21 on one socket fails: `igmp_max_memberships` is 20.

---

## Loopback off, on lo

The sender sets `IP_MULTICAST_LOOP` to 0.

```sh
./mcast recv A 239.1.2.3 5007 & sleep 0.3; ./mcast send 239.1.2.3 5007 2 0; wait
```

```output
sent 2 datagram(s) to 239.1.2.3:5007 (loop=0)
A got "tick 1 to 239.1.2.3" from 127.0.0.1:40684
A got "tick 2 to 239.1.2.3" from 127.0.0.1:40684
A: 2 datagram(s)
```

- The receiver still got both datagrams on `lo`; the likely reason is that a packet sent on the loopback device comes straight back in as received traffic.
- On a real interface, loop 0 is expected to stop the local copy: test on the interface you will use.

---

## Two groups on one port

A joins 239.1.1.1, B joins 239.2.2.2, both on port 5008; one datagram goes to 239.1.1.1.

```sh
./mcast recv A 239.1.1.1 5008 any & ./mcast recv B 239.2.2.2 5008 any & sleep 0.3; ./mcast send 239.1.1.1 5008 1; wait
./mcast recv A 239.1.1.1 5008 any 0 & ./mcast recv B 239.2.2.2 5008 any 0 & sleep 0.3; ./mcast send 239.1.1.1 5008 1; wait
./mcast recv A 239.1.1.1 5008 group & ./mcast recv B 239.2.2.2 5008 group & sleep 0.3; ./mcast send 239.1.1.1 5008 1; wait
```

```output
sent 1 datagram(s) to 239.1.1.1:5008 (loop=1)
A got "tick 1 to 239.1.1.1" from 127.0.0.1:55492
B got "tick 1 to 239.1.1.1" from 127.0.0.1:55492
B: 1 datagram(s)
A: 1 datagram(s)
```

```output
sent 1 datagram(s) to 239.1.1.1:5008 (loop=1)
A got "tick 1 to 239.1.1.1" from 127.0.0.1:56013
B: 0 datagram(s)
A: 1 datagram(s)
```

```output
sent 1 datagram(s) to 239.1.1.1:5008 (loop=1)
A got "tick 1 to 239.1.1.1" from 127.0.0.1:36673
B: 0 datagram(s)
A: 1 datagram(s)
```

- Bound to `0.0.0.0` with the default `IP_MULTICAST_ALL=1`, B receives a group it never joined.
- `IP_MULTICAST_ALL=0`, or binding to the group address, fixes it.

---

## Broadcast

The local table has a broadcast route on `lo`. Two receivers share port 5009.

```sh
ip route show table local dev lo
./mcast brecv A 5009 & ./mcast brecv B 5009 & sleep 0.3; ./mcast bsend 127.255.255.255 5009 0; ./mcast bsend 127.255.255.255 5009 1; wait
```

```output
local 127.0.0.0/8 proto kernel scope host src 127.0.0.1 
local 127.0.0.1 proto kernel scope host src 127.0.0.1 
broadcast 127.255.255.255 proto kernel scope link src 127.0.0.1 
```

```output
sendto 127.255.255.255: Permission denied (errno 13)
sent "hello, everyone" to 127.255.255.255:5009
A got "hello, everyone" from 127.0.0.1:53801
B got "hello, everyone" from 127.0.0.1:53801
B: 1 datagram(s)
A: 1 datagram(s)
```

- Without `SO_BROADCAST`, `sendto` fails with `EACCES` (errno 13).
- With it, every socket on the port gets a copy.

---

## Compare: unicast to a shared port

Two sockets with `SO_REUSEADDR` on port 5010, one ordinary datagram to 127.0.0.1.

```sh
./mcast brecv A 5010 & ./mcast brecv B 5010 & sleep 0.3; ./mcast bsend 127.0.0.1 5010 0; wait
```

```output
B got "hello, everyone" from 127.0.0.1:47671
sent "hello, everyone" to 127.0.0.1:5010
A: 0 datagram(s)
B: 1 datagram(s)
```

- Only one socket receives it (here B). Copies to every socket are a broadcast and multicast feature.

---

## Cheat sheet

- broadcast: `SO_BROADCAST` or `sendto` fails with `EACCES`; never routed; IPv6 has none
- multicast groups: 224.0.0.0/4; 224.0.0.0/24 never leaves the link; 239.0.0.0/8 for local use
- receiver: `SO_REUSEADDR`, `bind` the port, `IP_ADD_MEMBERSHIP` with a `struct ip_mreqn` (group + local interface)
- sender: no join; `IP_MULTICAST_IF`, `IP_MULTICAST_TTL` (default 1), `IP_MULTICAST_LOOP` (default 1), then `sendto` the group
- Linux: a socket bound to `0.0.0.0` hears every group joined on the system unless `IP_MULTICAST_ALL` is 0
- inspect: `ip maddr show`, `/proc/net/igmp`; limit: `net.ipv4.igmp_max_memberships` (20 here)
- IGMP reports go to 224.0.0.22 (v3), queries to 224.0.0.1; snooping switches use them
- still UDP: no acknowledgements, no ordering, no congestion control

Next: **net08**, socket options that matter.
