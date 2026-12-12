// net06: what the kernel does with a UDP datagram bigger than the MTU.
// For each case: set IP_MTU_DISCOVER, connect (no packet is sent), read IP_MTU,
// send one datagram, and count the fragments the kernel created (/proc/net/snmp).
// 192.0.2.1 is TEST-NET-1 (RFC 5737): routed to the default gateway, never answered.
#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

// the "Ip:" FragCreates counter from /proc/net/snmp (header line, then values)
static long frag_creates(void) {
    FILE *f = fopen("/proc/net/snmp", "r");
    char head[1024], vals[1024];
    long v = -1;
    while (f && fgets(head, sizeof head, f) && fgets(vals, sizeof vals, f)) {
        if (strncmp(head, "Ip:", 3) != 0)
            continue;
        char *hs, *vs;
        char *h = strtok_r(head, " \n", &hs), *x = strtok_r(vals, " \n", &vs);
        while (h && x) {
            if (strcmp(h, "FragCreates") == 0)
                v = atol(x);
            h = strtok_r(NULL, " \n", &hs);
            x = strtok_r(NULL, " \n", &vs);
        }
        break;
    }
    if (f)
        fclose(f);
    return v;
}

static void try_send(const char *ip, int mode, const char *mname, int size) {
    int s = socket(AF_INET, SOCK_DGRAM, 0);
    setsockopt(s, IPPROTO_IP, IP_MTU_DISCOVER, &mode, sizeof mode);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(9)};
    inet_pton(AF_INET, ip, &a.sin_addr);
    connect(s, (struct sockaddr *)&a, sizeof a);
    int mtu = 0;
    socklen_t len = sizeof mtu;
    getsockopt(s, IPPROTO_IP, IP_MTU, &mtu, &len);
    char *buf = calloc(size, 1);
    long before = frag_creates();
    ssize_t n = send(s, buf, size, 0);
    int err = errno;
    long frags = frag_creates() - before;
    printf("%-9s %-4s IP_MTU %5d  send %5d bytes: ", ip, mname, mtu, size);
    if (n < 0)
        printf("%s\n", strerror(err));
    else
        printf("ok, fragments created: %ld\n", frags);
    free(buf);
    close(s);
}

int main(void) {
    try_send("192.0.2.1", IP_PMTUDISC_DO, "DO", 1472);    // 1472 + 8 UDP + 20 IP = 1500
    try_send("192.0.2.1", IP_PMTUDISC_DO, "DO", 1473);    // one byte too many
    try_send("192.0.2.1", IP_PMTUDISC_WANT, "WANT", 3000);
    try_send("192.0.2.1", IP_PMTUDISC_DONT, "DONT", 3000);
    try_send("127.0.0.1", IP_PMTUDISC_DO, "DO", 3000);    // loopback: MTU 65536
    try_send("127.0.0.1", IP_PMTUDISC_DO, "DO", 65507);   // the largest UDP payload
    try_send("127.0.0.1", IP_PMTUDISC_DO, "DO", 65508);
    return 0;
}
