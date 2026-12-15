// reuse.c: SO_REUSEADDR vs SO_REUSEPORT, on loopback.
// usage: ./reuse restart 0|1   a server restart while its old connection is in TIME_WAIT;
//                              1 = the first server also set SO_REUSEADDR
//        ./reuse port          two listeners on one port
#include <errno.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static const char *name(int opt) {
    return opt == SO_REUSEADDR ? "SO_REUSEADDR" : opt == SO_REUSEPORT ? "SO_REUSEPORT" : "(no option)";
}

// Listen on 127.0.0.1:*port (0 = any free port, written back). Returns the fd or -1.
static int try_listen(int *port, int opt) {
    int s = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    if (opt)
        setsockopt(s, SOL_SOCKET, opt, &one, sizeof one);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(*port),
                            .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t al = sizeof a;
    if (bind(s, (struct sockaddr *)&a, al) != 0 || listen(s, 8) != 0) {
        printf("  listen %-13s -> %s\n", name(opt), strerror(errno));
        close(s);
        return -1;
    }
    getsockname(s, (struct sockaddr *)&a, &al);
    *port = ntohs(a.sin_port);
    printf("  listen %-13s -> ok\n", name(opt));
    return s;
}

int main(int argc, char **argv) {
    int port = 0;
    if (argc > 2 && strcmp(argv[1], "restart") == 0) {
        int first = atoi(argv[2]) ? SO_REUSEADDR : 0;
        printf("first server:\n");
        int ls = try_listen(&port, first);
        int c = socket(AF_INET, SOCK_STREAM, 0);
        struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(port),
                                .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
        connect(c, (struct sockaddr *)&a, sizeof a);
        int conn = accept(ls, NULL, NULL);
        close(conn);                 // the server closes the connection first ...
        close(ls);                   // ... and exits
        usleep(100000);
        close(c);                    // the client closes too
        usleep(100000);
        char cmd[96];
        snprintf(cmd, sizeof cmd, "ss -tan state time-wait '( sport = :%d )'", port);
        fflush(stdout);
        if (system(cmd) != 0)
            return 1;
        printf("restarted server, same port:\n");
        try_listen(&port, 0);
        try_listen(&port, SO_REUSEADDR);
    } else {
        int a = try_listen(&port, 0);
        try_listen(&port, 0);
        close(a);
        port = 0;
        try_listen(&port, SO_REUSEPORT);
        try_listen(&port, SO_REUSEPORT);
    }
    return 0;
}
