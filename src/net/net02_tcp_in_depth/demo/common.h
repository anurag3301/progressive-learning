/* net02 helpers: a loopback listener, a client, and TCP_INFO printing. */
#pragma once
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <linux/tcp.h>       /* the kernel's struct tcp_info (glibc's is older) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

#define DIE(what) do { perror(what); exit(1); } while (0)

static const char *STATES[] = {"?", "ESTABLISHED", "SYN_SENT", "SYN_RECV",
    "FIN_WAIT1", "FIN_WAIT2", "TIME_WAIT", "CLOSE", "CLOSE_WAIT", "LAST_ACK",
    "LISTEN", "CLOSING"};

static struct sockaddr_in loop_addr(int port) {
    struct sockaddr_in a = {0};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    return a;
}

static int listener(int port, int backlog, int reuse) {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) DIE("socket");
    if (reuse) setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof reuse);
    struct sockaddr_in a = loop_addr(port);
    if (bind(fd, (struct sockaddr *)&a, sizeof a) < 0) DIE("bind");
    if (listen(fd, backlog) < 0) DIE("listen");
    return fd;
}

__attribute__((unused)) static int dial(int port) {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a = loop_addr(port);
    if (connect(fd, (struct sockaddr *)&a, sizeof a) < 0) DIE("connect");
    return fd;
}

static int port_of(int fd) {          /* the port bind() or the kernel chose */
    struct sockaddr_in a;
    socklen_t len = sizeof a;
    getsockname(fd, (struct sockaddr *)&a, &len);
    return ntohs(a.sin_port);
}

static void ss(const char *args, int port) {   /* run ss, filtered on one port */
    char cmd[160];
    fflush(stdout);
    snprintf(cmd, sizeof cmd, "ss %s 'sport = :%d or dport = :%d'", args, port, port);
    if (system(cmd) != 0) perror("ss");
}

static struct tcp_info info(int fd) {
    struct tcp_info ti;
    socklen_t len = sizeof ti;
    memset(&ti, 0, sizeof ti);
    if (getsockopt(fd, IPPROTO_TCP, TCP_INFO, &ti, &len) < 0) DIE("TCP_INFO");
    return ti;
}

__attribute__((unused)) static const char *state(int fd) { return STATES[info(fd).tcpi_state]; }
