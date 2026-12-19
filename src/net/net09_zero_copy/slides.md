<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

---

## What you need

**gcc** and **strace** on Linux. Everything runs over loopback on one host, no root needed. These outputs are from a small VPS (2 vCPU Xeon E5-2680 v4, 653 MB RAM, Ubuntu 24.04):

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

One program, `zc.c`, sends a file over a TCP connection in five modes: `rw`, `mmap`, `sendfile`, `splice` and `zerocopy`.

---

## zc.c: one file, five ways to send it

The sender is the parent process; a forked child receives with `recv(MSG_TRUNC)`, which discards TCP data without copying it, so the printed times and CPU use are the sender's only.

```c zc.c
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
```

---

## Build it and make a test file

A 128 MiB file of random bytes; `cat` reads it once so it sits in the page cache before we time anything.

```sh
gcc -O2 -Wall -o zc zc.c
head -c 128M /dev/urandom > big.bin && ls -l big.bin
cat big.bin > /dev/null
```

```output
$ head -c 128M /dev/urandom > big.bin && ls -l big.bin
-rw-rw-r-- 1 anurag anurag 134217728 Dec 19 04:02 big.bin
```

---

## Five ways, timed

Each line: wall time, throughput, the sender's user and system CPU time (`getrusage`), and how many send-side syscalls the loop made.

```sh
for m in rw mmap sendfile splice zerocopy; do ./zc $m big.bin; done
```

```output
$ for m in rw mmap sendfile splice zerocopy; do ./zc $m big.bin; done
rw        128 MiB in  103.4 ms =  1238 MiB/s   user   3.0 ms  sys  100.0 ms    4096 syscalls
mmap      128 MiB in   97.5 ms =  1313 MiB/s   user   1.0 ms  sys   95.9 ms    2048 syscalls
sendfile  128 MiB in   32.5 ms =  3938 MiB/s   user   0.0 ms  sys   32.1 ms       1 syscalls
splice    128 MiB in   40.3 ms =  3176 MiB/s   user   2.0 ms  sys   38.0 ms    4096 syscalls
zerocopy  128 MiB in  148.8 ms =   860 MiB/s   user   6.0 ms  sys  142.1 ms    2048 syscalls
          MSG_ZEROCOPY: 2048 sends, 2048 completed, kernel copied anyway: yes (SO_EE_CODE_ZEROCOPY_COPIED)
```

- Measured on a small VPS; numbers move from run to run.
- `sendfile` and `splice` are about 3x faster than the `read`/`write` loop: no CPU copy of the payload.
- `mmap` + `write` saves one copy but pays page faults; here it is about the same as `rw`.
- User time is near zero everywhere: the work is system time, inside the kernel.

---

## The same, three times

The script ran the loop three times. The order of the modes holds; the exact numbers do not.

```output
$ for m in rw mmap sendfile splice zerocopy; do ./zc $m big.bin; done
rw        128 MiB in  116.4 ms =  1100 MiB/s   user   0.9 ms  sys   97.2 ms    4096 syscalls
mmap      128 MiB in  140.2 ms =   913 MiB/s   user   5.1 ms  sys  125.9 ms    2048 syscalls
sendfile  128 MiB in   44.8 ms =  2860 MiB/s   user   0.0 ms  sys   41.7 ms       1 syscalls
splice    128 MiB in   49.1 ms =  2607 MiB/s   user   5.6 ms  sys   40.2 ms    4096 syscalls
zerocopy  128 MiB in  172.4 ms =   743 MiB/s   user   1.0 ms  sys  152.8 ms    2048 syscalls
          MSG_ZEROCOPY: 2048 sends, 2048 completed, kernel copied anyway: yes (SO_EE_CODE_ZEROCOPY_COPIED)

$ for m in rw mmap sendfile splice zerocopy; do ./zc $m big.bin; done
rw        128 MiB in  100.6 ms =  1272 MiB/s   user   6.0 ms  sys   94.1 ms    4096 syscalls
mmap      128 MiB in  106.3 ms =  1204 MiB/s   user   0.0 ms  sys  105.3 ms    2048 syscalls
sendfile  128 MiB in   35.9 ms =  3561 MiB/s   user   0.0 ms  sys   35.6 ms       1 syscalls
splice    128 MiB in   37.5 ms =  3411 MiB/s   user   1.1 ms  sys   35.2 ms    4096 syscalls
zerocopy  128 MiB in  149.7 ms =   855 MiB/s   user   3.8 ms  sys  143.0 ms    2048 syscalls
          MSG_ZEROCOPY: 2048 sends, 2048 completed, kernel copied anyway: yes (SO_EE_CODE_ZEROCOPY_COPIED)
```

(the first and third runs; the second is on the previous slide)

---

## strace: read and write

`-s 0` hides the data. fd 3 is the file, fd 5 the socket.

```sh
strace -s 0 -e trace=read,write ./zc rw big.bin 2>&1 | grep -E '^(read\(3|write\(5)' | head -4
```

```output
$ strace -s 0 -e trace=read,write ./zc rw big.bin 2>&1 | grep -E '^(read\(3|write\(5)' | head -4
read(3, ""..., 832)                     = 832
read(3, ""..., 65536)                   = 65536
write(5, ""..., 65536)                  = 65536
read(3, ""..., 65536)                   = 65536
```

- The 832-byte read is the dynamic loader reading libc (it also uses fd 3), not our file.
- Then the pattern: read 64 KiB, write 64 KiB, about 2048 times.

---

## strace: sendfile and splice

`sendfile` moved the whole file in one call; `splice` goes file (3) -> pipe write end (7), pipe read end (6) -> socket (5).

```sh
strace -e signal=none -e trace=sendfile ./zc sendfile big.bin 2>&1
strace -e trace=splice ./zc splice big.bin 2>&1 | head -4
```

```output
$ strace -e signal=none -e trace=sendfile ./zc sendfile big.bin 2>&1
sendfile(5, 3, [0] => [134217728], 134217728) = 134217728
sendfile  128 MiB in   36.0 ms =  3558 MiB/s   user   0.0 ms  sys   33.7 ms       1 syscalls
+++ exited with 0 +++

$ strace -e trace=splice ./zc splice big.bin 2>&1 | head -4
splice(3, [0], 7, NULL, 65536, SPLICE_F_MORE) = 65536
splice(6, NULL, 5, NULL, 65536, SPLICE_F_MORE) = 65536
splice(3, [65536], 7, NULL, 65536, SPLICE_F_MORE) = 65536
splice(6, NULL, 5, NULL, 65536, SPLICE_F_MORE) = 65536
```

- One `sendfile` call: 134217728 bytes, offset 0 to the end. A call moves at most 0x7ffff000 bytes, and may move less: loop.
- `SPLICE_F_MORE` tells TCP more data follows, like `MSG_MORE`.

---

## strace -c: counting the calls

Only the sender is traced (no `-f`), so the receiver's calls are not counted.

```sh
strace -c -e trace=read,write,sendfile,splice,sendto,recvmsg ./zc rw big.bin 2>&1 | tail -6
strace -c -e trace=read,write,sendfile,splice,sendto,recvmsg ./zc zerocopy big.bin 2>&1 | tail -8
```

```output
$ strace -c -e trace=read,write,sendfile,splice,sendto,recvmsg ./zc rw big.bin 2>&1 | tail -6
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 59.50    0.124900          60      2049           write
 40.50    0.085030          41      2050           read
------ ----------- ----------- --------- --------- ----------------
100.00    0.209930          51      4099           total

$ strace -c -e trace=read,write,sendfile,splice,sendto,recvmsg ./zc zerocopy big.bin 2>&1 | tail -8
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 83.13    0.176634          86      2048           sendto
 16.86    0.035827           9      3818      2048 recvmsg
  0.01    0.000020          20         1           write
  0.00    0.000006           6         1           read
------ ----------- ----------- --------- --------- ----------------
100.00    0.212487          36      5868      2048 total
```

- `send()` shows up as `sendto`.
- The zerocopy mode polls the error queue after every send; the `recvmsg` errors are EAGAIN (nothing to read yet).

---

## MSG_ZEROCOPY over loopback

Every completion came back with `SO_EE_CODE_ZEROCOPY_COPIED`: the kernel copied the data after all.

```output
$ for m in rw mmap sendfile splice zerocopy; do ./zc $m big.bin; done
rw        128 MiB in  103.4 ms =  1238 MiB/s   user   3.0 ms  sys  100.0 ms    4096 syscalls
mmap      128 MiB in   97.5 ms =  1313 MiB/s   user   1.0 ms  sys   95.9 ms    2048 syscalls
sendfile  128 MiB in   32.5 ms =  3938 MiB/s   user   0.0 ms  sys   32.1 ms       1 syscalls
splice    128 MiB in   40.3 ms =  3176 MiB/s   user   2.0 ms  sys   38.0 ms    4096 syscalls
zerocopy  128 MiB in  148.8 ms =   860 MiB/s   user   6.0 ms  sys  142.1 ms    2048 syscalls
          MSG_ZEROCOPY: 2048 sends, 2048 completed, kernel copied anyway: yes (SO_EE_CODE_ZEROCOPY_COPIED)
```

- The kernel doc (networking/msg_zerocopy) says packets sent with MSG_ZEROCOPY and looped to a local socket incur a deferred copy, because a local receiver might never read.
- So over loopback you pay the copy plus pinning plus notifications: the slowest mode here.
- Measure MSG_ZEROCOPY over a real network card; the doc says it generally pays off only for writes over ~10 KB.

---

## The ENOBUFS limit

Too many pinned pages make `send(MSG_ZEROCOPY)` fail with ENOBUFS: the socket's option memory or the locked-memory ulimit. zc.c then waits for completions and retries.

```sh
cat /proc/sys/net/core/optmem_max
```

```output
$ cat /proc/sys/net/core/optmem_max
131072
```

---

## Cheat sheet



- `read` + `write`: two CPU copies per byte (page cache -> your buffer -> socket buffer).
- `mmap` + `write`: one copy; page faults, and SIGBUS if the file is truncated.
- `sendfile(sock, file, &off, n)`: no user buffer; the socket references page-cache pages. Loop on short counts.
- `splice`: same idea through a pipe; also socket -> file and socket -> socket.
- `MSG_ZEROCOPY`: opt in with `SO_ZEROCOPY`; buffer stays untouchable until the completion on the error queue (`recvmsg(MSG_ERRQUEUE)`).
- Completions are ranges `[ee_info, ee_data]`; `SO_EE_CODE_ZEROCOPY_COPIED` means it copied anyway.
- Don't benchmark zero copy over loopback; don't use MSG_ZEROCOPY under ~10 KB.
- Keep a `read`/`write` fallback for EINVAL/ENOSYS from `sendfile`.

Next: **net04_epoll_tcp_server**, a non-blocking TCP server on epoll.
