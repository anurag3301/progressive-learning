// echo_client.c: connect, send each argument with its own write(), read the echo.
// usage: ./echo_client port msg...      (HOLD=1 waits 1 s before sending)
#include <arpa/inet.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int port = argc > 1 ? atoi(argv[1]) : 5555;
    setvbuf(stdout, NULL, _IOLBF, 0);

    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) { perror("socket"); return 1; }
    struct sockaddr_in addr = {0};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);
    inet_pton(AF_INET, "127.0.0.1", &addr.sin_addr);
    if (connect(fd, (struct sockaddr *)&addr, sizeof addr) < 0) {  // handshake
        perror("connect");
        return 1;
    }
    struct sockaddr_in me;
    socklen_t len = sizeof me;
    getsockname(fd, (struct sockaddr *)&me, &len);   // the port the kernel picked
    printf("client: connected from 127.0.0.1:%d\n", ntohs(me.sin_port));
    if (getenv("HOLD")) sleep(1);

    for (int i = 2; i < argc; ++i)
        if (write(fd, argv[i], strlen(argv[i])) < 0)  // one write() per argument
            perror("write");
    shutdown(fd, SHUT_WR);                            // "I am done sending"

    char buf[4096];
    ssize_t n;
    size_t total = 0;
    while ((n = read(fd, buf, sizeof buf)) > 0) {
        printf("client: got %zd bytes: \"%.*s\"\n", n, (int)n, buf);
        total += n;
    }
    printf("client: EOF after %zu bytes\n", total);
    close(fd);
    return 0;
}
