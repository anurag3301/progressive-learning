// zc.c: send one file over a TCP connection on loopback, five ways, and time it.
// usage: ./zc rw|mmap|sendfile|splice|zerocopy FILE
//   rw        read() into a 64 KiB user buffer, then write() it to the socket
//   mmap      mmap() the file, write() straight from the mapping
//   sendfile  sendfile(socket, file): the kernel moves the bytes, no user buffer
//   splice    file -> pipe -> socket with two splice() calls, no user buffer
//   zerocopy  mmap() + send(MSG_ZEROCOPY), completions read from the error queue
// The receiver is a forked child that discards the data with recv(MSG_TRUNC),
// so it copies nothing; the numbers are the sender's (this process only).
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/errqueue.h>
#include <netinet/in.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/sendfile.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define CHUNK (64 * 1024)

static void die(const char *what) { perror(what); exit(1); }

static double now_s(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

static void write_all(int fd, const char *p, size_t n) {
    while (n) {
        ssize_t w = write(fd, p, n);
        if (w < 0) die("write");
        p += w;
        n -= w;
    }
}

// MSG_ZEROCOPY: read completion notifications from the socket's error queue.
// Each one covers a range [lo, hi] of send() calls; returns how many it covered.
static long zc_completions(int s, int block, int *copied) {
    long done = 0;
    for (;;) {
        struct pollfd p = {.fd = s, .events = 0};
        if (block && poll(&p, 1, 1000) < 0) die("poll");
        char ctrl[128];
        struct msghdr m = {.msg_control = ctrl, .msg_controllen = sizeof ctrl};
        if (recvmsg(s, &m, MSG_ERRQUEUE) < 0) {
            if (errno == EAGAIN) return done;
            die("recvmsg(MSG_ERRQUEUE)");
        }
        for (struct cmsghdr *c = CMSG_FIRSTHDR(&m); c; c = CMSG_NXTHDR(&m, c)) {
            struct sock_extended_err *e = (void *)CMSG_DATA(c);
            if (e->ee_origin != SO_EE_ORIGIN_ZEROCOPY) continue;
            done += e->ee_data - e->ee_info + 1;
            if (e->ee_code & SO_EE_CODE_ZEROCOPY_COPIED) *copied = 1;
        }
        block = 0;
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s MODE FILE\n", argv[0]); return 2; }
    const char *mode = argv[1];
    int f = open(argv[2], O_RDONLY);
    if (f < 0) die("open");
    struct stat st;
    fstat(f, &st);
    size_t size = st.st_size;

    int ls = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t al = sizeof a;
    if (bind(ls, (struct sockaddr *)&a, al) || listen(ls, 1)) die("bind/listen");
    getsockname(ls, (struct sockaddr *)&a, &al);

    if (fork() == 0) {                    // receiver: count bytes, copy nothing
        int c = accept(ls, NULL, NULL);
        static char sink[CHUNK];
        size_t got = 0;
        ssize_t r;
        while ((r = recv(c, sink, sizeof sink, MSG_TRUNC)) > 0) got += r;
        if (got != size) fprintf(stderr, "receiver: got %zu of %zu bytes\n", got, size);
        _exit(got != size);
    }
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (connect(s, (struct sockaddr *)&a, al)) die("connect");

    struct rusage r0, r1;
    getrusage(RUSAGE_SELF, &r0);
    double t0 = now_s();
    long calls = 0, zc_sends = 0, zc_done = 0;
    int copied = 0;

    if (strcmp(mode, "rw") == 0) {
        static char buf[CHUNK];
        ssize_t n;
        while ((n = read(f, buf, sizeof buf)) > 0) {   // copy 1: page cache -> buf
            write_all(s, buf, n);                      // copy 2: buf -> socket
            calls += 2;
        }
    } else if (strcmp(mode, "mmap") == 0) {
        char *p = mmap(NULL, size, PROT_READ, MAP_PRIVATE, f, 0);
        if (p == MAP_FAILED) die("mmap");
        for (size_t off = 0; off < size; off += CHUNK, calls++)
            write_all(s, p + off, size - off < CHUNK ? size - off : CHUNK);
        munmap(p, size);
    } else if (strcmp(mode, "sendfile") == 0) {
        off_t off = 0;
        while ((size_t)off < size) {
            ssize_t n = sendfile(s, f, &off, size - off);
            if (n <= 0) die("sendfile");
            calls++;
        }
    } else if (strcmp(mode, "splice") == 0) {
        int pp[2];
        if (pipe(pp)) die("pipe");
        loff_t off = 0;
        while ((size_t)off < size) {
            ssize_t n = splice(f, &off, pp[1], NULL, CHUNK, SPLICE_F_MORE);
            if (n <= 0) die("splice file->pipe");
            calls++;
            while (n > 0) {
                ssize_t m = splice(pp[0], NULL, s, NULL, n, SPLICE_F_MORE);
                if (m <= 0) die("splice pipe->socket");
                n -= m;
                calls++;
            }
        }
    } else if (strcmp(mode, "zerocopy") == 0) {
        int one = 1;
        if (setsockopt(s, SOL_SOCKET, SO_ZEROCOPY, &one, sizeof one)) die("SO_ZEROCOPY");
        char *p = mmap(NULL, size, PROT_READ, MAP_PRIVATE, f, 0);
        if (p == MAP_FAILED) die("mmap");
        size_t off = 0;
        while (off < size) {
            size_t len = size - off < CHUNK ? size - off : CHUNK;
            ssize_t n = send(s, p + off, len, MSG_ZEROCOPY);
            calls++;
            if (n < 0 && errno == ENOBUFS) {           // too many pages pinned:
                zc_done += zc_completions(s, 1, &copied);  // wait for completions
                continue;
            }
            if (n < 0) die("send(MSG_ZEROCOPY)");
            off += n;
            zc_sends++;
            zc_done += zc_completions(s, 0, &copied);
        }
        while (zc_done < zc_sends)                      // the pages stay pinned
            zc_done += zc_completions(s, 1, &copied);   // until the kernel says so
        munmap(p, size);
    } else {
        fprintf(stderr, "unknown mode %s\n", mode);
        return 2;
    }
    shutdown(s, SHUT_WR);
    int status;
    wait(&status);
    double t = now_s() - t0;
    getrusage(RUSAGE_SELF, &r1);
    double us = (r1.ru_utime.tv_sec - r0.ru_utime.tv_sec) * 1e3 + (r1.ru_utime.tv_usec - r0.ru_utime.tv_usec) / 1e3;
    double sy = (r1.ru_stime.tv_sec - r0.ru_stime.tv_sec) * 1e3 + (r1.ru_stime.tv_usec - r0.ru_stime.tv_usec) / 1e3;
    printf("%-9s %zu MiB in %6.1f ms = %5.0f MiB/s   user %5.1f ms  sys %6.1f ms  %6ld syscalls\n",
           mode, size >> 20, t * 1e3, (size >> 20) / t, us, sy, calls);
    if (zc_sends)
        printf("          MSG_ZEROCOPY: %ld sends, %ld completed, kernel copied anyway: %s\n",
               zc_sends, zc_done, copied ? "yes (SO_EE_CODE_ZEROCOPY_COPIED)" : "no");
    return WIFEXITED(status) && WEXITSTATUS(status) == 0 ? 0 : 1;
}
