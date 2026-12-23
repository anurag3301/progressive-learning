// kinds.c: one socketpair per socket type. Send "hello" and
// "world" separately, then see what each recv() returns.
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static void try(int type, const char *name) {
    int sv[2];
    if (socketpair(AF_UNIX, type, 0, sv) < 0) {
        perror("socketpair");
        return;
    }
    send(sv[0], "hello", 5, 0);
    send(sv[0], "world", 5, 0);
    char buf[64];
    printf("%-15s", name);
    ssize_t n;
    while ((n = recv(sv[1], buf, sizeof buf, MSG_DONTWAIT)) > 0)
        printf("  recv %zd: \"%.*s\"", n, (int)n, buf);
    printf("\n");
    close(sv[0]);
    close(sv[1]);
}

int main(void) {
    try(SOCK_STREAM, "SOCK_STREAM");
    try(SOCK_DGRAM, "SOCK_DGRAM");
    try(SOCK_SEQPACKET, "SOCK_SEQPACKET");

    // a datagram bigger than the buffer is cut, and the rest lost
    int sv[2];
    socketpair(AF_UNIX, SOCK_DGRAM, 0, sv);
    send(sv[0], "a long datagram", 15, 0);
    char small[4];
    ssize_t n = recv(sv[1], small, sizeof small, MSG_TRUNC);
    printf("DGRAM, 4-byte buffer: recv returned %zd, got \"%.4s\"\n",
           n, small);
    n = recv(sv[1], small, sizeof small, MSG_DONTWAIT);
    printf("next recv: %zd (%s)\n", n, strerror(errno));
    return 0;
}
