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
