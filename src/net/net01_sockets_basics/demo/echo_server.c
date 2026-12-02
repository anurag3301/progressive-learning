// echo_server.c: a minimal iterative TCP echo server (net01).
// usage: ./echo_server [port] [clients] [slow]
#include <arpa/inet.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int port = argc > 1 ? atoi(argv[1]) : 5555;
    int clients = argc > 2 ? atoi(argv[2]) : 1;     // serve N clients, then exit
    int slow = argc > 3;                            // wait before the first read
    setvbuf(stdout, NULL, _IOLBF, 0);

    int lfd = socket(AF_INET, SOCK_STREAM, 0);      // 1. an endpoint: IPv4, TCP
    if (lfd < 0) { perror("socket"); return 1; }
    int one = 1;
    setsockopt(lfd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);

    struct sockaddr_in addr = {0};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);                    // network byte order
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);  // 127.0.0.1 only
    if (bind(lfd, (struct sockaddr *)&addr, sizeof addr) < 0) {   // 2. a name
        perror("bind");
        return 1;
    }
    if (listen(lfd, 16) < 0) { perror("listen"); return 1; }      // 3. passive
    printf("server: listening on 127.0.0.1:%d (fd %d)\n", port, lfd);

    for (int i = 0; i < clients; ++i) {
        struct sockaddr_in peer;
        socklen_t len = sizeof peer;
        int cfd = accept(lfd, (struct sockaddr *)&peer, &len);     // 4. a connection
        if (cfd < 0) { perror("accept"); continue; }
        char ip[INET_ADDRSTRLEN];
        inet_ntop(AF_INET, &peer.sin_addr, ip, sizeof ip);
        printf("server: accepted %s:%d as fd %d\n", ip, ntohs(peer.sin_port), cfd);
        if (slow) usleep(300000);
        char buf[4096];
        ssize_t n;
        while ((n = read(cfd, buf, sizeof buf)) > 0) {
            printf("server: read %zd bytes\n", n);
            if (write(cfd, buf, n) != n)   // a real server loops on partial writes
                perror("write");
        }
        printf("server: read returned %zd, closing fd %d\n", n, cfd);
        close(cfd);
    }
    close(lfd);
    return 0;
}
