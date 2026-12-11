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
