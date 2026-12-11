<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

GCC and strace on Linux, and network access to a DNS resolver. These outputs are from a small VPS (Ubuntu 24.04, kernel 6.8) whose resolver is 8.8.8.8. Addresses and TTLs in your output will differ.

```sh
gcc --version | head -1
grep -E '^nameserver' /etc/resolv.conf
```

```output
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
nameserver 8.8.8.8
nameserver 8.8.4.4
```

---

## Datagrams vs a byte stream: dgram.c

Four small experiments on the loopback address: boundaries, truncation, TCP for comparison, and a late error.

```c dgram.c
// net03: datagrams keep their boundaries, a byte stream does not.
//   1. three sendto() calls on UDP -> three separate recv() results
//   2. a 100-byte datagram read into a 16-byte buffer: the rest is gone (MSG_TRUNC)
//   3. the same three writes on TCP -> one read gets them glued together
//   4. UDP to a port nobody listens on: the error arrives on a later call
#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static struct sockaddr_in loopback(int port) {
    struct sockaddr_in a = {0};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    return a;
}

static int bound(int type, struct sockaddr_in *a) {
    int s = socket(AF_INET, type, 0);
    *a = loopback(0);                       // port 0: let the kernel pick one
    bind(s, (struct sockaddr *)a, sizeof *a);
    socklen_t len = sizeof *a;
    getsockname(s, (struct sockaddr *)a, &len);
    return s;
}

int main(void) {
    const char *msgs[] = {"one", "two two", "three three three"};
    char buf[256];

    // 1. UDP keeps message boundaries
    struct sockaddr_in ra;
    int rx = bound(SOCK_DGRAM, &ra);
    int tx = socket(AF_INET, SOCK_DGRAM, 0);
    for (int i = 0; i < 3; i++)
        sendto(tx, msgs[i], strlen(msgs[i]), 0, (struct sockaddr *)&ra, sizeof ra);
    printf("UDP: 3 sendto() calls to port %d\n", ntohs(ra.sin_port));
    for (int i = 0; i < 3; i++) {
        ssize_t n = recv(rx, buf, sizeof buf, 0);
        printf("  recv #%d: %zd bytes \"%.*s\"\n", i + 1, n, (int)n, buf);
    }

    // 2. a datagram bigger than the buffer is truncated, the tail is discarded
    char big[100];
    memset(big, 'x', sizeof big);
    sendto(tx, big, sizeof big, 0, (struct sockaddr *)&ra, sizeof ra);
    sendto(tx, "next", 4, 0, (struct sockaddr *)&ra, sizeof ra);
    char small[16];
    ssize_t n = recv(rx, small, sizeof small, MSG_TRUNC);
    printf("UDP: 100-byte datagram, 16-byte buffer: recv returned %zd (MSG_TRUNC: real size)\n", n);
    n = recv(rx, buf, sizeof buf, 0);
    printf("  next recv: %zd bytes \"%.*s\" (the other 84 bytes are gone)\n", n, (int)n, buf);

    // 3. TCP is a byte stream: the three writes arrive as one run of bytes
    struct sockaddr_in la;
    int ls = bound(SOCK_STREAM, &la);
    listen(ls, 1);
    int c = socket(AF_INET, SOCK_STREAM, 0);
    connect(c, (struct sockaddr *)&la, sizeof la);
    int sv = accept(ls, NULL, NULL);
    for (int i = 0; i < 3; i++)
        if (write(c, msgs[i], strlen(msgs[i])) < 0)
            perror("write");
    usleep(100000);                          // let all three arrive
    n = read(sv, buf, sizeof buf);
    printf("TCP: 3 write() calls, one read(): %zd bytes \"%.*s\"\n", n, (int)n, buf);

    // 4. UDP to a closed port: ICMP port unreachable comes back as ECONNREFUSED,
    //    on a connected socket, on the NEXT call
    struct sockaddr_in dead = loopback(9);   // discard port: nothing listens here
    int u = socket(AF_INET, SOCK_DGRAM, 0);
    connect(u, (struct sockaddr *)&dead, sizeof dead);
    ssize_t s = send(u, "hello?", 6, 0);
    printf("UDP to port 9: send returned %zd\n", s);
    usleep(100000);
    n = recv(u, buf, sizeof buf, MSG_DONTWAIT);
    printf("  then recv returned %zd: %s\n", n, n < 0 ? strerror(errno) : "data");
    close(u); close(c); close(sv); close(ls); close(tx); close(rx);
    return 0;
}
```

---

## Run it

```sh
gcc -O2 -Wall dgram.c -o dgram
./dgram
```

```output
UDP: 3 sendto() calls to port 33483
  recv #1: 3 bytes "one"
  recv #2: 7 bytes "two two"
  recv #3: 17 bytes "three three three"
UDP: 100-byte datagram, 16-byte buffer: recv returned 100 (MSG_TRUNC: real size)
  next recv: 4 bytes "next" (the other 84 bytes are gone)
TCP: 3 write() calls, one read(): 27 bytes "onetwo twothree three three"
UDP to port 9: send returned 6
  then recv returned -1: Connection refused
```

- three `sendto` calls, three `recv` results: UDP keeps message boundaries
- `MSG_TRUNC` makes `recv` return the real size (100); the 84 bytes that did not fit are gone
- TCP glued the three writes into one 27-byte read: a stream needs framing
- `send` to a closed port succeeded; the ICMP error showed up on the **next** call as `Connection refused`

---

## A DNS client by hand: dnsq.c

Builds the 12-byte header and the question (RFC 1035), sends one datagram to port 53 of the first `nameserver` in `/etc/resolv.conf`, and decodes the reply, including compressed names.

```c dnsq.c
// net03: a DNS query built by hand (RFC 1035), sent in one UDP datagram,
// and the reply decoded field by field.
//   ./dnsq NAME [A|AAAA] [SERVER]      default type A, server: the first
//   "nameserver" line of /etc/resolv.conf, as the C library would use
#include <arpa/inet.h>
#include <netinet/in.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>

static void hexdump(const char *title, const uint8_t *p, int n) {
    printf("%s (%d bytes):\n", title, n);
    for (int i = 0; i < n; i += 16) {
        printf("  %04x ", i);
        for (int j = i; j < i + 16 && j < n; j++)
            printf(" %02x", p[j]);
        printf("\n");
    }
}

static void put16(uint8_t *p, uint16_t v) { p[0] = v >> 8; p[1] = v & 0xff; }
static uint16_t get16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }

// header (12 bytes) + QNAME as length-prefixed labels + QTYPE + QCLASS
static int build_query(uint8_t *q, const char *name, uint16_t type) {
    memset(q, 0, 12);
    put16(q + 0, 0x1234);        // ID: a real resolver picks a random one
    put16(q + 2, 0x0100);        // flags: QR=0 (query), RD=1 (recursion desired)
    put16(q + 4, 1);             // QDCOUNT: one question
    int n = 12;
    const char *s = name;
    while (*s) {                 // "example.com" -> 07 example 03 com 00
        const char *dot = strchr(s, '.');
        int len = dot ? (int)(dot - s) : (int)strlen(s);
        q[n++] = (uint8_t)len;
        memcpy(q + n, s, len);
        n += len;
        s += len + (dot ? 1 : 0);
    }
    q[n++] = 0;
    put16(q + n, type); n += 2;  // QTYPE: 1 = A, 28 = AAAA
    put16(q + n, 1); n += 2;     // QCLASS: 1 = IN
    return n;
}

// read a possibly compressed name at off; returns the offset after it
static int read_name(const uint8_t *m, int len, int off, char *out) {
    int end = -1, hops = 0;
    out[0] = 0;
    while (off < len && m[off]) {
        if ((m[off] & 0xc0) == 0xc0) {          // 11xxxxxx: a pointer to an earlier name
            if (end < 0) end = off + 2;
            off = (m[off] & 0x3f) << 8 | m[off + 1];
            if (++hops > 20) break;
            continue;
        }
        int l = m[off];
        strncat(out, (const char *)m + off + 1, l);
        strcat(out, ".");
        off += l + 1;
    }
    if (!out[0])
        strcpy(out, ".");                       // the root zone
    return end >= 0 ? end : off + 1;
}

static const char *first_nameserver(void) {
    static char ip[64] = "127.0.0.53";
    char line[256];
    FILE *f = fopen("/etc/resolv.conf", "r");
    while (f && fgets(line, sizeof line, f))
        if (sscanf(line, "nameserver %63s", ip) == 1)
            break;
    if (f) fclose(f);
    return ip;
}

static const char *tname(uint16_t t) {
    return t == 1 ? "A" : t == 28 ? "AAAA" : t == 5 ? "CNAME" : t == 6 ? "SOA" : "?";
}

int main(int argc, char **argv) {
    const char *name = argc > 1 ? argv[1] : "example.com";
    uint16_t type = (argc > 2 && !strcasecmp(argv[2], "AAAA")) ? 28 : 1;
    const char *server = argc > 3 ? argv[3] : first_nameserver();
    setvbuf(stdout, NULL, _IOLBF, 0);          // keep stdout and stderr in order

    uint8_t q[512], r[1500];
    int qn = build_query(q, name, type);
    printf("server %s, port 53\n", server);
    hexdump("query", q, qn);

    int s = socket(AF_INET, SOCK_DGRAM, 0);
    struct timeval tv = {3, 0};
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
    struct sockaddr_in to = {0};
    to.sin_family = AF_INET;
    to.sin_port = htons(53);
    inet_pton(AF_INET, server, &to.sin_addr);
    sendto(s, q, qn, 0, (struct sockaddr *)&to, sizeof to);   // the whole query: one datagram

    struct sockaddr_in from;
    socklen_t fl = sizeof from;
    int rn = (int)recvfrom(s, r, sizeof r, 0, (struct sockaddr *)&from, &fl);
    if (rn < 0) { perror("recvfrom"); return 1; }
    hexdump("reply", r, rn);

    uint16_t flags = get16(r + 2);
    printf("header: id=0x%04x QR=%d opcode=%d AA=%d TC=%d RD=%d RA=%d rcode=%d%s\n",
           get16(r), flags >> 15, (flags >> 11) & 15, (flags >> 10) & 1, (flags >> 9) & 1,
           (flags >> 8) & 1, (flags >> 7) & 1, flags & 15,
           (flags & 15) == 3 ? " (NXDOMAIN)" : (flags & 15) == 0 ? " (NOERROR)" : "");
    printf("counts: question=%d answer=%d authority=%d additional=%d\n",
           get16(r + 4), get16(r + 6), get16(r + 8), get16(r + 10));
    if (get16(r) != 0x1234) { printf("ID mismatch: not our reply\n"); return 1; }

    char nm[256];
    int off = read_name(r, rn, 12, nm);
    printf("question: %s %s IN\n", nm, tname(get16(r + off)));
    off += 4;
    int rrs = get16(r + 6) + get16(r + 8);
    for (int i = 0; i < rrs && off < rn; i++) {
        int at = off;
        off = read_name(r, rn, off, nm);
        uint16_t t = get16(r + off), cls = get16(r + off + 2), rdlen = get16(r + off + 8);
        uint32_t ttl = (uint32_t)get16(r + off + 4) << 16 | get16(r + off + 6);
        off += 10;
        char val[256] = "";
        if (t == 1 && rdlen == 4)
            inet_ntop(AF_INET, r + off, val, sizeof val);
        else if (t == 28 && rdlen == 16)
            inet_ntop(AF_INET6, r + off, val, sizeof val);
        else if (t == 5 || t == 6)
            read_name(r, rn, off, val);
        char how[48] = "";
        if (r[at] >= 0xc0)
            snprintf(how, sizeof how, "  (name: pointer to offset %d)", (r[at] & 0x3f) << 8 | r[at + 1]);
        printf("%s @%d: %s %s class=%d ttl=%u rdlength=%d %s%s\n",
               i < get16(r + 6) ? "answer" : "authority", at, nm, tname(t), cls, ttl, rdlen, val, how);
        off += rdlen;
    }
    close(s);
    return 0;
}
```

---

## Query and reply for example.com

```sh
gcc -O2 -Wall dnsq.c -o dnsq
./dnsq example.com
```

```output
server 8.8.8.8, port 53
query (29 bytes):
  0000  12 34 01 00 00 01 00 00 00 00 00 00 07 65 78 61
  0010  6d 70 6c 65 03 63 6f 6d 00 00 01 00 01
reply (61 bytes):
  0000  12 34 81 80 00 01 00 02 00 00 00 00 07 65 78 61
  0010  6d 70 6c 65 03 63 6f 6d 00 00 01 00 01 c0 0c 00
  0020  01 00 01 00 00 01 04 00 04 68 14 17 9a c0 0c 00
  0030  01 00 01 00 00 01 04 00 04 ac 42 93 f3
header: id=0x1234 QR=1 opcode=0 AA=0 TC=0 RD=1 RA=1 rcode=0 (NOERROR)
counts: question=1 answer=2 authority=0 additional=0
question: example.com. A IN
answer @29: example.com. A class=1 ttl=260 rdlength=4 104.20.23.154  (name: pointer to offset 12)
answer @45: example.com. A class=1 ttl=260 rdlength=4 172.66.147.243  (name: pointer to offset 12)
```

- query: `12 34` ID, `01 00` flags (RD), counts 1/0/0/0, `07 example 03 com 00`, type `00 01` (A), class `00 01` (IN)
- reply flags `81 80`: response, RD, RA, rcode 0
- each answer starts with `c0 0c`: a pointer to offset 12, the name in the question

---

## Compression with a CNAME

```sh
./dnsq www.github.com
```

```output
server 8.8.8.8, port 53
query (32 bytes):
  0000  12 34 01 00 00 01 00 00 00 00 00 00 03 77 77 77
  0010  06 67 69 74 68 75 62 03 63 6f 6d 00 00 01 00 01
reply (62 bytes):
  0000  12 34 81 80 00 01 00 02 00 00 00 00 03 77 77 77
  0010  06 67 69 74 68 75 62 03 63 6f 6d 00 00 01 00 01
  0020  c0 0c 00 05 00 01 00 00 0a 05 00 02 c0 10 c0 10
  0030  00 01 00 01 00 00 00 3c 00 04 87 eb 95 90
header: id=0x1234 QR=1 opcode=0 AA=0 TC=0 RD=1 RA=1 rcode=0 (NOERROR)
counts: question=1 answer=2 authority=0 additional=0
question: www.github.com. A IN
answer @32: www.github.com. CNAME class=1 ttl=2565 rdlength=2 github.com.  (name: pointer to offset 12)
answer @46: github.com. A class=1 ttl=60 rdlength=4 135.235.149.144  (name: pointer to offset 16)
```

- the CNAME's data is just `c0 10`: offset 16, where `06 github 03 com 00` starts inside the question
- the A record's name is that same pointer

---

## Names that do not exist

```sh
./dnsq no-such-name.invalid
./dnsq no-such-name.example.com
```

```output
server 8.8.8.8, port 53
query (38 bytes):
  0000  12 34 01 00 00 01 00 00 00 00 00 00 0c 6e 6f 2d
  0010  73 75 63 68 2d 6e 61 6d 65 07 69 6e 76 61 6c 69
  0020  64 00 00 01 00 01
reply (113 bytes):
  0000  12 34 81 83 00 01 00 00 00 01 00 00 0c 6e 6f 2d
  0010  73 75 63 68 2d 6e 61 6d 65 07 69 6e 76 61 6c 69
  0020  64 00 00 01 00 01 00 00 06 00 01 00 01 50 bd 00
  0030  40 01 61 0c 72 6f 6f 74 2d 73 65 72 76 65 72 73
  0040  03 6e 65 74 00 05 6e 73 74 6c 64 0c 76 65 72 69
  0050  73 69 67 6e 2d 67 72 73 03 63 6f 6d 00 78 c4 27
  0060  8e 00 00 07 08 00 00 03 84 00 09 3a 80 00 01 51
  0070  80
header: id=0x1234 QR=1 opcode=0 AA=0 TC=0 RD=1 RA=1 rcode=3 (NXDOMAIN)
counts: question=1 answer=0 authority=1 additional=0
question: no-such-name.invalid. A IN
authority @38: . SOA class=1 ttl=86205 rdlength=64 a.root-servers.net.
```

```output
server 8.8.8.8, port 53
query (42 bytes):
  0000  12 34 01 00 00 01 00 00 00 00 00 00 0c 6e 6f 2d
  0010  73 75 63 68 2d 6e 61 6d 65 07 65 78 61 6d 70 6c
  0020  65 03 63 6f 6d 00 00 01 00 01
reply (104 bytes):
  0000  12 34 81 80 00 01 00 00 00 01 00 00 0c 6e 6f 2d
  0010  73 75 63 68 2d 6e 61 6d 65 07 65 78 61 6d 70 6c
  0020  65 03 63 6f 6d 00 00 01 00 01 c0 19 00 06 00 01
  0030  00 00 07 00 00 32 07 65 6c 6c 69 6f 74 74 02 6e
  0040  73 0a 63 6c 6f 75 64 66 6c 61 72 65 c0 21 03 64
  0050  6e 73 c0 41 90 5f 18 95 00 00 27 10 00 00 09 60
  0060  00 09 3a 80 00 00 07 08
header: id=0x1234 QR=1 opcode=0 AA=0 TC=0 RD=1 RA=1 rcode=0 (NOERROR)
counts: question=1 answer=0 authority=1 additional=0
question: no-such-name.example.com. A IN
authority @42: example.com. SOA class=1 ttl=1792 rdlength=50 elliott.ns.cloudflare.com.  (name: pointer to offset 25)
```

- `.invalid` is reserved (RFC 6761): rcode 3, **NXDOMAIN**, with the root zone's SOA
- the missing name under example.com came back as rcode 0 with **zero answers** and the zone's SOA: check the answer count, not only the rcode

---

## The same bytes, seen by strace

```sh
strace -x -s 128 -e trace=sendto,recvfrom ./dnsq example.com 2>&1 >/dev/null
```

```output
sendto(3, "\x12\x34\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00\x07\x65\x78\x61\x6d\x70\x6c\x65\x03\x63\x6f\x6d\x00\x00\x01\x00\x01", 29, 0, {sa_family=AF_INET, sin_port=htons(53), sin_addr=inet_addr("8.8.8.8")}, 16) = 29
recvfrom(3, "\x12\x34\x81\x80\x00\x01\x00\x02\x00\x00\x00\x00\x07\x65\x78\x61\x6d\x70\x6c\x65\x03\x63\x6f\x6d\x00\x00\x01\x00\x01\xc0\x0c\x00\x01\x00\x01\x00\x00\x01\x2c\x00\x04\x68\x14\x17\x9a\xc0\x0c\x00\x01\x00\x01\x00\x00\x01\x2c\x00\x04\xac\x42\x93\xf3", 1500, 0, {sa_family=AF_INET, sin_port=htons(53), sin_addr=inet_addr("8.8.8.8")}, [16]) = 61
+++ exited with 0 +++
```

- `sendto` carries exactly the 29-byte query; the kernel adds the UDP (8 bytes) and IPv4 (20 bytes) headers below this point
- the TTL here is `01 2c` = 300, not 260: a separate query, probably answered from a different cache

---

## What the C library does

```sh
getent ahostsv4 example.com
strace -f -e trace=socket,connect,sendto,sendmmsg,recvfrom getent ahostsv4 example.com 2>&1 >/dev/null | grep -v '^+++'
```

```output
172.66.147.243  STREAM example.com
172.66.147.243  DGRAM  
172.66.147.243  RAW    
104.20.23.154   STREAM 
104.20.23.154   DGRAM  
104.20.23.154   RAW    
```

```output
socket(AF_NETLINK, SOCK_RAW|SOCK_CLOEXEC, NETLINK_ROUTE) = 3
sendto(3, [{nlmsg_len=20, nlmsg_type=RTM_GETADDR, nlmsg_flags=NLM_F_REQUEST|NLM_F_DUMP, nlmsg_seq=1797030720, nlmsg_pid=0}, {ifa_family=AF_UNSPEC, ...}], 20, 0, {sa_family=AF_NETLINK, nl_pid=0, nl_groups=00000000}, 12) = 20
socket(AF_UNIX, SOCK_STREAM|SOCK_CLOEXEC|SOCK_NONBLOCK, 0) = 4
connect(4, {sa_family=AF_UNIX, sun_path="/var/run/nscd/socket"}, 110) = -1 ENOENT (No such file or directory)
socket(AF_UNIX, SOCK_STREAM|SOCK_CLOEXEC|SOCK_NONBLOCK, 0) = 3
connect(3, {sa_family=AF_UNIX, sun_path="/var/run/nscd/socket"}, 110) = -1 ENOENT (No such file or directory)
socket(AF_INET, SOCK_DGRAM|SOCK_CLOEXEC|SOCK_NONBLOCK, IPPROTO_IP) = 3
connect(3, {sa_family=AF_INET, sin_port=htons(53), sin_addr=inet_addr("8.8.8.8")}, 16) = 0
sendto(3, "\247h\1\0\0\1\0\0\0\0\0\0\7example\3com\0\0\1\0\1", 29, MSG_NOSIGNAL, NULL, 0) = 29
recvfrom(3, "\247h\201\200\0\1\0\2\0\0\0\0\7example\3com\0\0\1\0\1\300\f\0"..., 1024, 0, {sa_family=AF_INET, sin_port=htons(53), sin_addr=inet_addr("8.8.8.8")}, [28 => 16]) = 61
socket(AF_INET, SOCK_DGRAM|SOCK_CLOEXEC, IPPROTO_IP) = 3
connect(3, {sa_family=AF_INET, sin_port=htons(0), sin_addr=inet_addr("104.20.23.154")}, 16) = 0
connect(3, {sa_family=AF_UNSPEC, sa_data="\0\0\0\0\0\0\0\0\0\0\0\0\0\0"}, 16) = 0
connect(3, {sa_family=AF_INET, sin_port=htons(0), sin_addr=inet_addr("172.66.147.243")}, 16) = 0
```

- it tries nscd first (not installed here), then a connected UDP socket to 8.8.8.8:53
- same 29-byte layout as ours, but a **random ID** in the first two bytes (RFC 5452 also asks for a random source port)
- the port-0 `connect` calls send nothing: they ask the kernel which source address it would use, to sort the results

---

## On the wire (needs root, not run here)

```sh capture.sh
#!/bin/sh
# net03: capture the DNS exchange on the wire. NOT run for the video: capturing
# packets needs root (or CAP_NET_RAW), which the VPS user does not have.
# On your own machine, in one terminal:
sudo tcpdump -i any -n -vv -X 'udp port 53'
# or with Wireshark's command-line tool, decoding every field:
#   sudo tshark -i any -f 'udp port 53' -V
# and in another terminal:
#   ./dnsq example.com 1.1.1.1      # straight to a public resolver, so it leaves the host
```

- run the capture in one terminal and `./dnsq example.com 1.1.1.1` in another
- Wireshark/tshark shows Ethernet, IPv4, UDP and DNS; the DNS bytes match the dump from `dnsq`

---

## Cheat sheet

- UDP header: source port, destination port, length, checksum (8 bytes, RFC 768); no connection, no retransmission, no ordering
- one `recv` returns one whole datagram; a short buffer truncates it (`MSG_TRUNC` reports the real size)
- TCP is a byte stream: protocols on it need framing (DNS over TCP: a 2-byte length prefix)
- on a connected UDP socket, ICMP errors arrive on a later call as `ECONNREFUSED`
- DNS: 12-byte header (ID, flags, 4 counts), names as length-prefixed labels, `c0 xx` pointers for compression
- classic DNS over UDP is limited to 512 bytes; bigger answers set TC and the client retries over TCP (or uses EDNS0)
- always: timeouts, retries, and check the reply's source and ID

Next: **net06**, IP, routing and the MTU.
