// fdsend.c: open a file, read its first line, delete it, then
// hand the open fd to whoever connects, with SCM_RIGHTS.
#define _GNU_SOURCE
#include <fcntl.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

static int send_fd(int sock, int fd) {
    char byte = 'F';                       // must send >= 1 byte
    struct iovec iov = {.iov_base = &byte, .iov_len = 1};
    union {                                // aligned cmsg buffer
        char buf[CMSG_SPACE(sizeof(int))];
        struct cmsghdr align;
    } u;
    struct msghdr m = {.msg_iov = &iov, .msg_iovlen = 1,
                       .msg_control = u.buf,
                       .msg_controllen = sizeof u.buf};
    struct cmsghdr *c = CMSG_FIRSTHDR(&m);
    c->cmsg_level = SOL_SOCKET;
    c->cmsg_type = SCM_RIGHTS;
    c->cmsg_len = CMSG_LEN(sizeof(int));
    memcpy(CMSG_DATA(c), &fd, sizeof(int));
    return sendmsg(sock, &m, 0);
}

int main(void) {
    int fd = open("secret.txt", O_RDONLY);
    char line[64];
    ssize_t n = read(fd, line, 25);        // the first line
    printf("fdsend: fd %d, read %zd bytes: %.*s", fd, n, (int)n, line);
    unlink("secret.txt");                  // no path any more
    puts("fdsend: unlinked secret.txt");

    struct sockaddr_un a = {.sun_family = AF_UNIX};
    memcpy(a.sun_path + 1, "pl-fdpass", 9);
    socklen_t len = offsetof(struct sockaddr_un, sun_path) + 10;
    int s = socket(AF_UNIX, SOCK_STREAM, 0);
    if (bind(s, (struct sockaddr *)&a, len) < 0) {
        perror("bind");
        return 1;
    }
    listen(s, 1);
    fflush(stdout);
    int c = accept(s, NULL, NULL);
    struct ucred cr;
    socklen_t cl = sizeof cr;
    getsockopt(c, SOL_SOCKET, SO_PEERCRED, &cr, &cl);
    printf("fdsend: client pid %d, uid %d: sending fd %d\n",
           cr.pid, cr.uid, fd);
    send_fd(c, fd);
    close(fd);                             // our copy is gone too
    close(c);
    return 0;
}
