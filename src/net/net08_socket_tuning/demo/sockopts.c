// sockopts.c: what the kernel does with buffer-size and keepalive options.
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <stdio.h>
#include <sys/socket.h>

static int get(int s, int level, int opt) {
    int v = -1;
    socklen_t l = sizeof v;
    getsockopt(s, level, opt, &v, &l);
    return v;
}

static void set(int s, int level, int opt, int v) {
    if (setsockopt(s, level, opt, &v, sizeof v) != 0)
        perror("setsockopt");
}

int main(void) {
    int s = socket(AF_INET, SOCK_STREAM, 0);
    printf("new TCP socket: SO_RCVBUF %d, SO_SNDBUF %d, TCP_NODELAY %d\n",
           get(s, SOL_SOCKET, SO_RCVBUF), get(s, SOL_SOCKET, SO_SNDBUF),
           get(s, IPPROTO_TCP, TCP_NODELAY));

    int asks[] = {1000, 65536, 1000000};
    for (int i = 0; i < 3; i++) {
        set(s, SOL_SOCKET, SO_RCVBUF, asks[i]);
        printf("asked SO_RCVBUF %7d -> got %7d\n", asks[i], get(s, SOL_SOCKET, SO_RCVBUF));
    }

    printf("SO_KEEPALIVE %d (off by default)\n", get(s, SOL_SOCKET, SO_KEEPALIVE));
    set(s, SOL_SOCKET, SO_KEEPALIVE, 1);
    printf("keepalive on: idle %d s, interval %d s, probes %d\n",
           get(s, IPPROTO_TCP, TCP_KEEPIDLE), get(s, IPPROTO_TCP, TCP_KEEPINTVL),
           get(s, IPPROTO_TCP, TCP_KEEPCNT));
    set(s, IPPROTO_TCP, TCP_KEEPIDLE, 30);
    set(s, IPPROTO_TCP, TCP_KEEPINTVL, 5);
    set(s, IPPROTO_TCP, TCP_KEEPCNT, 3);
    printf("tuned:        idle %d s, interval %d s, probes %d\n",
           get(s, IPPROTO_TCP, TCP_KEEPIDLE), get(s, IPPROTO_TCP, TCP_KEEPINTVL),
           get(s, IPPROTO_TCP, TCP_KEEPCNT));
    return 0;
}
