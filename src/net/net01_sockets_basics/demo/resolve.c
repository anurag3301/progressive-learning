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
