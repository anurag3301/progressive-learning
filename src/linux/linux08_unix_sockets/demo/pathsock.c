// pathsock.c: a stream socket bound to a file path. The child
// connects as a client; the server asks the kernel who it is.
#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);     // line-buffered
    struct sockaddr_un a = {.sun_family = AF_UNIX};
    strcpy(a.sun_path, "demo.sock");      // a file in the cwd
    printf("sizeof sun_path = %zu\n", sizeof a.sun_path);

    int s = socket(AF_UNIX, SOCK_STREAM, 0);
    if (bind(s, (struct sockaddr *)&a, sizeof a) < 0) {
        perror("bind");                   // file already there?
        return 1;
    }
    listen(s, 8);

    pid_t pid = fork();
    if (pid == 0) {                       // child: the client
        int c = socket(AF_UNIX, SOCK_STREAM, 0);
        connect(c, (struct sockaddr *)&a, sizeof a);
        if (write(c, "ping", 4) != 4)
            return 1;
        char buf[16];
        ssize_t n = read(c, buf, sizeof buf);
        printf("client: got \"%.*s\"\n", (int)n, buf);
        return 0;
    }
    int c = accept(s, NULL, NULL);
    struct ucred cr;
    socklen_t len = sizeof cr;
    getsockopt(c, SOL_SOCKET, SO_PEERCRED, &cr, &len);
    printf("server: peer pid %d uid %d gid %d (child is %d)\n",
           cr.pid, cr.uid, cr.gid, pid);
    char buf[16];
    ssize_t n = read(c, buf, sizeof buf);
    printf("server: got \"%.*s\"\n", (int)n, buf);
    if (write(c, "pong", 4) != 4)
        return 1;
    waitpid(pid, NULL, 0);
    return 0;                             // note: no unlink()
}
