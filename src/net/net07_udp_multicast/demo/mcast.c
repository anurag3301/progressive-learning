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
