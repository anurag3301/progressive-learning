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
