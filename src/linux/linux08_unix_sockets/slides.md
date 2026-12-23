<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c   source file (the word after the language is its path relative to demo/)
  ```sh         commands to type
  ```output     what they printed (real, from demo/out.txt)
-->

---

## What you need

**gcc**, **strace** and **ss** (iproute2) on Linux. These outputs are from a small VPS (2 vCPU Xeon E5-2680 v4, Ubuntu 24.04):

```sh
uname -r
gcc --version | head -1
```

```output
$ uname -r
6.8.0-31-generic

$ gcc --version | head -1
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Each `.c` file is a standalone program. `run.sh` runs every command below in order.

---

## kinds.c: stream, datagram, seqpacket

```c kinds.c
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
```

```sh
gcc -O2 -Wall kinds.c -o kinds
./kinds
```

```output
$ gcc -O2 -Wall kinds.c -o kinds

$ ./kinds
SOCK_STREAM      recv 10: "helloworld"
SOCK_DGRAM       recv 5: "hello"  recv 5: "world"
SOCK_SEQPACKET   recv 5: "hello"  recv 5: "world"
DGRAM, 4-byte buffer: recv returned 15, got "a lo"
next recv: -1 (Resource temporarily unavailable)
```

- `SOCK_STREAM` glued the two sends into one 10-byte read: a stream has no message boundaries.
- `SOCK_DGRAM` and `SOCK_SEQPACKET` keep them. Unix datagrams are reliable and in order (man 7 unix).
- A datagram bigger than the buffer is truncated; with `MSG_TRUNC`, `recv` returns the real size (15). The rest is discarded.

---

## pathsock.c: a socket file

```c pathsock.c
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
```

```sh
gcc -O2 -Wall pathsock.c -o pathsock
./pathsock
```

```output
$ gcc -O2 -Wall pathsock.c -o pathsock

$ ./pathsock
sizeof sun_path = 108
server: peer pid 910104 uid 1000 gid 1000 (child is 910104)
server: got "ping"
client: got "pong"
```

- Same calls as TCP: `socket`, `bind`, `listen`, `accept`, `connect`; only the address differs.
- `SO_PEERCRED` gives the peer's pid, uid and gid, recorded by the kernel at `connect()`. The pid matches the child.
- `sun_path` is 108 bytes here: longer paths do not fit.

---

## The file stays behind

```sh
ls -l demo.sock | cut -c1-10
stat -c '%F' demo.sock
./pathsock
rm demo.sock
```

```output
$ ls -l demo.sock | cut -c1-10
srwxrwxr-x

$ stat -c '%F' demo.sock
socket

$ ./pathsock
sizeof sun_path = 108
bind: Address already in use

$ rm demo.sock
```

- File type `s`: a socket. Connecting needs write permission on it, so file permissions are the access control.
- The second run fails with `EADDRINUSE`: closing the socket does not remove the file. Unlink before `bind`, and on shutdown.

---

## abstract.c: no file at all

```c abstract.c
// abstract.c: a socket in the abstract namespace. The name
// starts with a NUL byte: no file, gone when the socket closes.
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

int main(void) {
    struct sockaddr_un a = {.sun_family = AF_UNIX};
    const char *name = "pl-demo";
    memcpy(a.sun_path + 1, name, strlen(name));   // sun_path[0] = 0
    socklen_t len = offsetof(struct sockaddr_un, sun_path)
                    + 1 + strlen(name);           // no trailing NUL

    int s = socket(AF_UNIX, SOCK_STREAM, 0);
    if (bind(s, (struct sockaddr *)&a, len) < 0) {
        perror("bind");
        return 1;
    }
    listen(s, 8);
    puts("bound. in /proc/net/unix:");
    fflush(stdout);
    int rc = system("grep pl-demo /proc/net/unix | awk '{print $NF}'");
    rc = system("ls pl-demo 2>&1");
    close(s);
    puts("closed. in /proc/net/unix:");
    fflush(stdout);
    rc = system("grep -c pl-demo /proc/net/unix");
    return rc == -1;
}
```

```sh
gcc -O2 -Wall abstract.c -o abstract
./abstract
```

```output
$ gcc -O2 -Wall abstract.c -o abstract

$ ./abstract
bound. in /proc/net/unix:
@pl-demo
ls: cannot access 'pl-demo': No such file or directory
closed. in /proc/net/unix:
0
```

- `sun_path[0] == 0` selects the abstract namespace (Linux only). The length counts the name bytes, without a trailing NUL.
- `/proc/net/unix` shows it as `@pl-demo`; there is no file, and the name disappears on `close`.

---

## fdsend.c: send an open fd

Opens a file, reads the first line, unlinks it, then passes the fd with `SCM_RIGHTS`.

```c fdsend.c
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
```

- The fd travels as ancillary data (`msg_control`) next to at least one real byte.
- Use `CMSG_SPACE`, `CMSG_LEN`, `CMSG_FIRSTHDR` and `CMSG_DATA`: they handle alignment and padding.
- `SO_PEERCRED` tells the sender who it is handing the file to.

---

## fdrecv.c: receive it and read

```c fdrecv.c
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
```

```sh
gcc -O2 -Wall fdsend.c -o fdsend
gcc -O2 -Wall fdrecv.c -o fdrecv
printf 'line 1: opened by fdsend\nline 2: read by fdrecv\n' > secret.txt
./fdsend & sleep 0.5; ./fdrecv; wait
ls secret.txt
```

```output
$ gcc -O2 -Wall fdsend.c -o fdsend

$ gcc -O2 -Wall fdrecv.c -o fdrecv

$ printf 'line 1: opened by fdsend\nline 2: read by fdrecv\n' > secret.txt

$ ./fdsend & sleep 0.5; ./fdrecv; wait
fdsend: fd 3, read 25 bytes: line 1: opened by fdsend
fdsend: unlinked secret.txt
fdsend: client pid 910146, uid 1000: sending fd 3
fdrecv: got fd 4 -> secret.txt (deleted)
fdrecv: offset is 25
fdrecv: read 23 bytes: line 2: read by fdrecv

$ ls secret.txt
ls: cannot access 'secret.txt': No such file or directory
```

- The receiver gets a new fd number (4: its socket already uses 3), pointing to the same open file description.
- The offset is 25, where fdsend stopped: the offset is shared.
- The file has no name any more (`(deleted)`), yet fdrecv reads its second line.

---

## strace: the fd in recvmsg

```sh
printf 'line 1: opened by fdsend\nline 2: read by fdrecv\n' > secret.txt
./fdsend > /dev/null & sleep 0.5; strace -e trace=connect,recvmsg ./fdrecv 2>&1 | grep -v '^fdrecv'; wait
```

```output
$ printf 'line 1: opened by fdsend\nline 2: read by fdrecv\n' > secret.txt

$ ./fdsend > /dev/null & sleep 0.5; strace -e trace=connect,recvmsg ./fdrecv 2>&1 | grep -v '^fdrecv'; wait
connect(3, {sa_family=AF_UNIX, sun_path=@"pl-fdpass"}, 12) = 0
recvmsg(3, {msg_name=NULL, msg_namelen=0, msg_iov=[{iov_base="F", iov_len=1}], msg_iovlen=1, msg_control=[{cmsg_len=20, cmsg_level=SOL_SOCKET, cmsg_type=SCM_RIGHTS, cmsg_data=[4]}], msg_controllen=24, msg_flags=0}, 0) = 1
+++ exited with 0 +++
```

- `sun_path=@"pl-fdpass"`: strace writes the leading NUL of an abstract name as `@`.
- `cmsg_type=SCM_RIGHTS, cmsg_data=[4]`: the fd number as already installed in the receiver.

---

## Who uses Unix sockets here

```sh
ss -xl | wc -l
ss -xl | awk '{print $5}' | grep -E 'systemd/(journal|notify|private)|dbus' | sort | head -5
```

```output
$ ss -xl | wc -l
31

$ ss -xl | awk '{print $5}' | grep -E 'systemd/(journal|notify|private)|dbus' | sort | head -5
/run/dbus/system_bus_socket
/run/systemd/journal/io.systemd.journal
/run/systemd/journal/stdout
/run/systemd/journal/syslog
/run/systemd/private
```

- 31 lines including the header: the systemd journal, the systemd manager and the D-Bus system bus among them.

---

## bench.c: AF_UNIX vs TCP loopback

```c bench.c
// bench.c: ping-pong latency and bulk throughput, AF_UNIX
// socketpair vs TCP over 127.0.0.1. Timings vary between runs.
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

enum { ROUNDS = 50000, CHUNK = 65536, TOTAL_MB = 256 };

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

static void xwrite(int fd, const void *p, size_t n) {
    if (write(fd, p, n) != (ssize_t)n) {
        perror("write");
        exit(1);
    }
}

static void tcp_pair(int sv[2]) {         // a connected TCP pair
    int l = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    struct sockaddr_in a = {.sin_family = AF_INET,
                            .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t len = sizeof a;
    bind(l, (struct sockaddr *)&a, len);  // port 0: any free port
    listen(l, 1);
    getsockname(l, (struct sockaddr *)&a, &len);
    sv[0] = socket(AF_INET, SOCK_STREAM, 0);
    connect(sv[0], (struct sockaddr *)&a, len);
    sv[1] = accept(l, NULL, NULL);
    for (int i = 0; i < 2; i++)
        setsockopt(sv[i], IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
    close(l);
}

static void run(const char *name, int sv[2]) {
    static char buf[CHUNK];
    fflush(stdout);                       // before fork
    pid_t pid = fork();
    if (pid == 0) {                       // child: echo, then sink
        close(sv[0]);
        for (int i = 0; i < ROUNDS; i++)
            if (read(sv[1], buf, 1) == 1)
                xwrite(sv[1], buf, 1);
        while (read(sv[1], buf, CHUNK) > 0) {}
        _exit(0);                         // no stdio flush
    }
    close(sv[1]);
    double t0 = now();
    for (int i = 0; i < ROUNDS; i++) {
        xwrite(sv[0], "x", 1);
        if (read(sv[0], buf, 1) != 1)
            exit(1);
    }
    double t1 = now();
    for (long sent = 0; sent < TOTAL_MB * 1048576L; sent += CHUNK)
        xwrite(sv[0], buf, CHUNK);
    close(sv[0]);
    waitpid(pid, NULL, 0);
    double t2 = now();
    printf("%-12s round trip %5.1f us   bulk %5.0f MB/s\n", name,
           (t1 - t0) / ROUNDS * 1e6, TOTAL_MB / (t2 - t1));
}

int main(void) {
    int sv[2];
    socketpair(AF_UNIX, SOCK_STREAM, 0, sv);
    run("AF_UNIX", sv);
    tcp_pair(sv);
    run("TCP loopback", sv);
    return 0;
}
```

```sh
gcc -O2 -Wall bench.c -o bench
./bench
./bench
```

```output
$ gcc -O2 -Wall bench.c -o bench

$ ./bench
AF_UNIX      round trip  32.3 us   bulk  4115 MB/s
TCP loopback round trip  84.5 us   bulk  2154 MB/s

$ ./bench
AF_UNIX      round trip  32.9 us   bulk  4159 MB/s
TCP loopback round trip  78.4 us   bulk  2531 MB/s
```

- Measured on a small VPS (2 vCPU); numbers vary between runs.
- Round trips took about 32 us over a Unix socket and about 80 us over TCP loopback; bulk was about 4 GB/s vs 2 to 2.5 GB/s.
- `fflush(stdout)` before `fork()` and `_exit()` in the child keep stdio buffers from being printed twice.

---

## Cheat sheet

- `socketpair(AF_UNIX, type, 0, sv)`: two connected sockets, no address.
- Stream = bytes; `SOCK_DGRAM` and `SOCK_SEQPACKET` keep message boundaries, reliably.
- Path names create a socket file: `unlink` before `bind`. Permissions on it control who can connect.
- Abstract names: `sun_path[0] = 0`, length = offset + 1 + name length; gone on close.
- `getsockopt(fd, SOL_SOCKET, SO_PEERCRED, ...)`: the peer's pid, uid, gid from the kernel.
- `sendmsg` / `recvmsg` with `SCM_RIGHTS` pass open fds; the receiver shares the open file description.
- Size the control buffer with `CMSG_SPACE`; use `MSG_CMSG_CLOEXEC`; close fds you receive.
- Locally, Unix sockets beat TCP loopback on latency and throughput.

Next: **linux09_timers_eventfd**, timerfd, eventfd and signalfd.
