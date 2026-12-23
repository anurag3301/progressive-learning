// fdrecv.c: connect to fdsend, receive an open fd, and read
// from a file that no longer has a name.
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

static int recv_fd(int sock) {
    char byte;
    struct iovec iov = {.iov_base = &byte, .iov_len = 1};
    union {
        char buf[CMSG_SPACE(sizeof(int))];
        struct cmsghdr align;
    } u;
    struct msghdr m = {.msg_iov = &iov, .msg_iovlen = 1,
                       .msg_control = u.buf,
                       .msg_controllen = sizeof u.buf};
    if (recvmsg(sock, &m, 0) <= 0)
        return -1;
    struct cmsghdr *c = CMSG_FIRSTHDR(&m);
    if (!c || c->cmsg_type != SCM_RIGHTS)
        return -1;
    int fd;
    memcpy(&fd, CMSG_DATA(c), sizeof(int));
    return fd;
}

int main(void) {
    struct sockaddr_un a = {.sun_family = AF_UNIX};
    memcpy(a.sun_path + 1, "pl-fdpass", 9);
    socklen_t len = offsetof(struct sockaddr_un, sun_path) + 10;
    int s = socket(AF_UNIX, SOCK_STREAM, 0);
    if (connect(s, (struct sockaddr *)&a, len) < 0) {
        perror("connect");
        return 1;
    }
    int fd = recv_fd(s);
    char path[64], link[256];
    snprintf(path, sizeof path, "/proc/self/fd/%d", fd);
    ssize_t k = readlink(path, link, sizeof link - 1);
    link[k > 0 ? k : 0] = 0;
    printf("fdrecv: got fd %d -> %s\n", fd, strrchr(link, '/') + 1);
    printf("fdrecv: offset is %ld\n", (long)lseek(fd, 0, SEEK_CUR));
    char buf[64];
    ssize_t n = read(fd, buf, sizeof buf);
    printf("fdrecv: read %zd bytes: %.*s", n, (int)n, buf);
    return 0;
}
