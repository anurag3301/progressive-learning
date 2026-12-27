<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c   source file (the word after the language is its path relative to demo/)
  ```sh         commands to type
  ```output     what they printed (real, from demo/out.txt)
-->

---

## What you need

Linux 6.1 or newer for the flags used here, and **g++**. No liburing: `uring.h` uses the raw system calls. Measured on a small VPS (Ubuntu 24.04, kernel 6.8, 2 vCPU Xeon E5-2680 v4).

```output
$ uname -r; cat /proc/sys/kernel/io_uring_disabled
6.8.0-31-generic
0
```

- `io_uring_disabled`: 0 = allowed, 1 = only privileged users and one group, 2 = nobody.
- The epoll server and the load generator come from **net04_epoll_tcp_server** (`server.cpp`, `load.cpp`, `unique_fd.h`). `run.sh` builds them from there.

---

## uring.h: a small wrapper

```cpp uring.h
// uring.h: the smallest useful io_uring wrapper, on the raw syscalls (net10).
// Real programs should use liburing; this shows what it does.
#pragma once
#include <linux/io_uring.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <unistd.h>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <cstring>

template <class T> T load(T* p) { return __atomic_load_n(p, __ATOMIC_ACQUIRE); }
template <class T> void store(T* p, T v) { __atomic_store_n(p, v, __ATOMIC_RELEASE); }

struct Ring {
    int fd;
    unsigned entries, sq_mask, cq_mask, tail = 0;       // tail: filled, maybe not published
    unsigned *sq_head, *sq_tail, *sq_array, *cq_head, *cq_tail;
    io_uring_sqe* sqes;
    io_uring_cqe* cqes;
    long enters = 0;                                    // how many io_uring_enter calls

    explicit Ring(unsigned n, unsigned flags = 0) {
        io_uring_params p{};
        p.flags = flags;
        fd = syscall(SYS_io_uring_setup, n, &p);
        if (fd < 0) { perror("io_uring_setup"); exit(1); }
        entries = p.sq_entries;
        size_t sq = p.sq_off.array + p.sq_entries * sizeof(unsigned);
        size_t cq = p.cq_off.cqes + p.cq_entries * sizeof(io_uring_cqe);
        char* r = (char*)map(sq > cq ? sq : cq, IORING_OFF_SQ_RING);   // both rings, one mapping
        sqes = (io_uring_sqe*)map(p.sq_entries * sizeof(io_uring_sqe), IORING_OFF_SQES);
        sq_head = (unsigned*)(r + p.sq_off.head);
        sq_tail = (unsigned*)(r + p.sq_off.tail);
        sq_mask = *(unsigned*)(r + p.sq_off.ring_mask);
        sq_array = (unsigned*)(r + p.sq_off.array);
        cq_head = (unsigned*)(r + p.cq_off.head);
        cq_tail = (unsigned*)(r + p.cq_off.tail);
        cq_mask = *(unsigned*)(r + p.cq_off.ring_mask);
        cqes = (io_uring_cqe*)(r + p.cq_off.cqes);
    }

    // The next free request. Fill it; nothing happens before enter().
    io_uring_sqe* get(int op, int file, const void* addr, unsigned len, __u64 user_data) {
        if (tail - load(sq_head) == entries) enter(0);  // queue full: hand it over first
        io_uring_sqe* s = &sqes[tail & sq_mask];
        memset(s, 0, sizeof *s);
        s->opcode = op;
        s->fd = file;
        s->addr = (__u64)addr;
        s->len = len;
        s->user_data = user_data;
        sq_array[tail & sq_mask] = tail & sq_mask;
        tail++;
        return s;
    }

    // One syscall: submit everything that is filled, and wait for `want` completions.
    int enter(unsigned want) {
        store(sq_tail, tail);                           // publish the requests
        for (;;) {
            unsigned n = tail - load(sq_head);
            enters++;
            int r = syscall(SYS_io_uring_enter, fd, n, want, want ? IORING_ENTER_GETEVENTS : 0, nullptr, 0);
            if (r >= 0) return r;
            if (errno != EINTR) { perror("io_uring_enter"); exit(1); }
        }
    }

    // Call f for every completion that is ready. No syscall.
    template <class F> int drain(F f) {
        unsigned h = *cq_head, t = load(cq_tail);
        int n = t - h;
        for (; h != t; h++) {
            io_uring_cqe c = cqes[h & cq_mask];
            store(cq_head, h + 1);                      // the slot is free again
            f(c);
        }
        return n;
    }

private:
    void* map(size_t len, off_t off) {
        void* p = mmap(nullptr, len, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_POPULATE, fd, off);
        if (p == MAP_FAILED) { perror("mmap"); exit(1); }
        return p;
    }
};
```

- `get()` fills a request, `enter()` publishes the tail and calls the kernel, `drain()` reads the results without a system call.
- Release when you write an index, acquire when you read the kernel's index.
- In a real project, use liburing.

---

## first.cpp: four requests, one call

```cpp first.cpp
// first.cpp: four requests, one syscall. Watch the order of the completions.
#include "uring.h"

int main() {
    Ring ring(8);
    int p[2];
    if (pipe(p) < 0) return 1;
    char in[16] = {};

    ring.get(IORING_OP_READ, p[0], in, sizeof in, 1);       // the pipe is still empty
    ring.get(IORING_OP_NOP, -1, nullptr, 0, 2);             // does nothing
    ring.get(IORING_OP_RECV, 99, in, sizeof in, 3);         // there is no fd 99
    ring.get(IORING_OP_WRITE, p[1], "hello", 5, 4);         // fills the pipe

    int n = ring.enter(4);                                  // submit 4, wait for 4
    printf("submitted %d requests with %ld syscall\n", n, ring.enters);
    ring.drain([](const io_uring_cqe& c) {
        printf("user_data %llu  res %3d  %s\n", c.user_data, c.res, c.res < 0 ? strerror(-c.res) : "ok");
    });
    printf("the read got: %s\n", in);
    return 0;
}
```

```sh
g++ -std=c++17 -O2 -Wall -o first first.cpp && ./first
```

```output
$ g++ -std=c++17 -O2 -Wall -o first first.cpp && ./first
submitted 4 requests with 1 syscall
user_data 2  res   0  ok
user_data 3  res  -9  Bad file descriptor
user_data 4  res   5  ok
user_data 1  res   5  ok
the read got: hello
```

- Request 1 was submitted first and completed last: the pipe was empty until request 4 ran.
- An error is a negative number in `res`. The other requests are not affected.

---

## lifetime.cpp: who owns the buffer?

```cpp lifetime.cpp
// lifetime.cpp: BUG on purpose: the buffer is freed while the kernel still owns it.
#include "uring.h"

int main() {
    Ring ring(8);
    int p[2];
    if (pipe(p) < 0) return 1;

    char* buf = new char[64];
    ring.get(IORING_OP_READ, p[0], buf, 64, 1);
    ring.enter(0);                          // submitted, but the pipe is empty: not complete
    delete[] buf;                           // too early!

    char* note = new char[64];              // malloc may hand out the same memory again
    strcpy(note, "my important note");
    printf("before: %s\n", note);
    if (write(p[1], "XXXXXXXX", 8) != 8) return 1;      // now the read can complete
    ring.enter(1);
    printf("after:  %s\n", note);
    delete[] note;
    return 0;
}
```

```sh
g++ -std=c++17 -O2 -Wall -o lifetime lifetime.cpp && ./lifetime
g++ -std=c++17 -g -fsanitize=address -o lifetime_asan lifetime.cpp && ./lifetime_asan; echo exit status $?
```

```output
$ g++ -std=c++17 -O2 -Wall -o lifetime lifetime.cpp && ./lifetime
before: my important note
after:  XXXXXXXXtant note

$ g++ -std=c++17 -g -fsanitize=address -o lifetime_asan lifetime.cpp && ./lifetime_asan; echo exit status $?
before: my important note
after:  my important note
exit status 0
```

- The kernel wrote into memory that had been freed and handed out again.
- AddressSanitizer reports nothing: it does not see writes made by the kernel.

---

## echo.cpp: one request per operation

```cpp echo.cpp
// echo.cpp: a TCP echo server where accept, recv and send are io_uring requests (net10).
// usage: ./echo [port]      one request per operation, one buffer per connection
// SIGTERM arrives through a signalfd, which is read by the ring too.
#include "uring.h"
#include <netinet/in.h>
#include <signal.h>
#include <sys/signalfd.h>
#include <sys/socket.h>
#include <memory>
#include <vector>

enum Op : __u64 { ACCEPT, RECV, SEND, CLOSE, SIGNAL };
static __u64 tag(Op op, int fd) { return (__u64)op << 32 | (unsigned)fd; }

struct Conn {
    char buf[64 * 1024];
    int len = 0, off = 0;                  // received, and already sent back
};

int main(int argc, char** argv) {
    int port = argc > 1 ? atoi(argv[1]) : 5601;
    sigset_t mask;
    sigemptyset(&mask);
    sigaddset(&mask, SIGTERM);
    sigprocmask(SIG_BLOCK, &mask, nullptr);
    int sfd = signalfd(-1, &mask, SFD_CLOEXEC);
    signalfd_siginfo si;

    int lfd = socket(AF_INET, SOCK_STREAM | SOCK_CLOEXEC, 0), one = 1;
    setsockopt(lfd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(lfd, (sockaddr*)&a, sizeof a) < 0 || listen(lfd, SOMAXCONN) < 0) { perror("listen"); return 1; }

    Ring ring(1024, IORING_SETUP_SINGLE_ISSUER | IORING_SETUP_DEFER_TASKRUN);
    std::vector<std::unique_ptr<Conn>> conns(65536);           // indexed by fd
    long accepted = 0, closed = 0, completions = 0, short_sends = 0;
    long long in = 0, out = 0;

    auto accept = [&] { ring.get(IORING_OP_ACCEPT, lfd, nullptr, 0, tag(ACCEPT, lfd))->accept_flags = SOCK_CLOEXEC; };
    auto recv = [&](int fd) { ring.get(IORING_OP_RECV, fd, conns[fd]->buf, sizeof conns[fd]->buf, tag(RECV, fd)); };
    auto send = [&](int fd) {
        Conn& c = *conns[fd];
        ring.get(IORING_OP_SEND, fd, c.buf + c.off, c.len - c.off, tag(SEND, fd))->msg_flags = MSG_NOSIGNAL;
    };
    auto close = [&](int fd) { ring.get(IORING_OP_CLOSE, fd, nullptr, 0, tag(CLOSE, fd)); };

    accept();
    ring.get(IORING_OP_READ, sfd, &si, sizeof si, tag(SIGNAL, sfd));
    for (bool running = true; running;) {
        ring.enter(1);                                         // submit all, wait for at least one
        completions += ring.drain([&](const io_uring_cqe& cq) {
            Op op = Op(cq.user_data >> 32);
            int fd = (int)cq.user_data, res = cq.res;
            switch (op) {
            case ACCEPT:                                       // res = the new socket
                accept();                                      // ask for the next one
                if (res < 0) { fprintf(stderr, "accept: %s\n", strerror(-res)); break; }
                conns[res] = std::make_unique<Conn>();
                accepted++;
                recv(res);
                break;
            case RECV:                                         // res = bytes that are in buf NOW
                if (res <= 0) { close(fd); break; }
                in += res;
                conns[fd]->len = res;
                conns[fd]->off = 0;
                send(fd);
                break;
            case SEND:                                         // res = bytes that were taken
                if (res < 0) { close(fd); break; }
                out += res;
                conns[fd]->off += res;
                if (conns[fd]->off < conns[fd]->len) { short_sends++; send(fd); }   // the rest
                else recv(fd);
                break;
            case CLOSE:
                closed++;
                break;
            case SIGNAL:
                running = false;
                break;
            }
        });
    }
    printf("echo: accepted %ld, closed %ld, bytes in %lld, out %lld, short sends %ld\n",
           accepted, closed, in, out, short_sends);
    printf("echo: completions %ld, io_uring_enter calls %ld, %.1f completions per call\n",
           completions, ring.enters, (double)completions / ring.enters);
    return 0;
}
```

- `user_data` holds the operation and the file descriptor.
- Each connection has at most one request in flight.

---

## Run the echo server

```sh
g++ -std=c++17 -O2 -Wall -o echo echo.cpp
./echo 5601 &
./load 5601 200 100 512
kill -TERM %1
```

```output
$ ./load 5601 200 100 512
load: 200 clients x 100 round trips of 512 bytes
load: connected 200, round trips 20000, bytes echoed 10240000, wrong bytes 0
load: 0.34 s, 58561 round trips/s, latency p50 3236 us, p99 5054 us, max 16790 us

$ kill -TERM %1
echo: accepted 200, closed 200, bytes in 10240000, out 10240000, short sends 0
echo: completions 40601, io_uring_enter calls 8562, 4.7 completions per call

$ ./load 5601 slow 16
slow: sent 16 MiB, started reading after 1 s, got 16777216 bytes back, 0 wrong, 1.03 s

$ kill -TERM %1
echo: accepted 1, closed 1, bytes in 16777216, out 16777216, short sends 5
echo: completions 531, io_uring_enter calls 531, 1.0 completions per call
```

- No wrong bytes, and several completions for each call.
- The slow client reads nothing for a second: short sends happen, and are handled.

---

## multi.cpp: multishot and a buffer ring

```cpp multi.cpp
// multi.cpp: the echo server with multishot accept, multishot recv and a buffer ring (net10).
// usage: ./multi [port] [buffers]     buffers: a power of two, 4 KiB each, shared by everybody
#include "uring.h"
#include <netinet/in.h>
#include <signal.h>
#include <sys/signalfd.h>
#include <sys/socket.h>
#include <deque>
#include <vector>

enum Op : __u64 { ACCEPT, RECV, SEND, CLOSE, SIGNAL };
static __u64 tag(Op op, int fd) { return (__u64)op << 32 | (unsigned)fd; }

constexpr unsigned BUF = 4096;
struct Piece { unsigned short bid; int len, off; };
struct Conn {
    std::deque<Piece> out;                 // received buffers, waiting to be sent back
    bool receiving = false;                // a multishot recv is active
    bool eof = false;
};

struct Pool {                              // buffers that the kernel picks from
    unsigned n;
    char* mem;
    io_uring_buf_ring* br;
    unsigned short tail = 0;
    Pool(Ring& r, unsigned count) : n(count) {
        size_t rb = n * sizeof(io_uring_buf);
        mem = (char*)mmap(nullptr, n * BUF, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        br = (io_uring_buf_ring*)mmap(nullptr, rb, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        io_uring_buf_reg reg{};
        reg.ring_addr = (__u64)br;
        reg.ring_entries = n;
        reg.bgid = 0;                      // buffer group 0
        if (syscall(SYS_io_uring_register, r.fd, IORING_REGISTER_PBUF_RING, &reg, 1) < 0) { perror("register"); exit(1); }
        for (unsigned i = 0; i < n; i++) give(i);
    }
    char* at(unsigned bid) { return mem + (size_t)bid * BUF; }
    void give(unsigned short bid) {        // hand a buffer (back) to the kernel
        io_uring_buf* b = (io_uring_buf*)br + (tail & (n - 1));
        b->addr = (__u64)at(bid);
        b->len = BUF;
        b->bid = bid;
        store(&br->tail, ++tail);
    }
};

int main(int argc, char** argv) {
    int port = argc > 1 ? atoi(argv[1]) : 5602;
    sigset_t mask;
    sigemptyset(&mask);
    sigaddset(&mask, SIGTERM);
    sigprocmask(SIG_BLOCK, &mask, nullptr);
    int sfd = signalfd(-1, &mask, SFD_CLOEXEC);
    signalfd_siginfo si;

    int lfd = socket(AF_INET, SOCK_STREAM | SOCK_CLOEXEC, 0), one = 1;
    setsockopt(lfd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(lfd, (sockaddr*)&a, sizeof a) < 0 || listen(lfd, SOMAXCONN) < 0) { perror("listen"); return 1; }

    Ring ring(1024, IORING_SETUP_SINGLE_ISSUER | IORING_SETUP_DEFER_TASKRUN);
    Pool pool(ring, argc > 2 ? atoi(argv[2]) : 1024);
    std::vector<Conn> conns(65536);                            // indexed by fd
    std::vector<int> starved;                                  // recv ended with ENOBUFS
    long accepted = 0, closed = 0, completions = 0, armed = 0, nobufs = 0;
    long long in = 0, out = 0;

    auto accept = [&] {
        io_uring_sqe* s = ring.get(IORING_OP_ACCEPT, lfd, nullptr, 0, tag(ACCEPT, lfd));
        s->accept_flags = SOCK_CLOEXEC;
        s->ioprio = IORING_ACCEPT_MULTISHOT;                   // one request, many sockets
    };
    auto recv = [&](int fd) {
        io_uring_sqe* s = ring.get(IORING_OP_RECV, fd, nullptr, 0, tag(RECV, fd));   // no buffer!
        s->ioprio = IORING_RECV_MULTISHOT;                     // one request, many receives
        s->flags = IOSQE_BUFFER_SELECT;                        // the kernel picks one...
        s->buf_group = 0;                                      // ...from this group
        conns[fd].receiving = true;
        armed++;
    };
    auto send = [&](int fd) {
        Piece& p = conns[fd].out.front();
        ring.get(IORING_OP_SEND, fd, pool.at(p.bid) + p.off, p.len - p.off, tag(SEND, fd))->msg_flags = MSG_NOSIGNAL;
    };
    auto maybe_close = [&](int fd) {                           // nothing in flight any more?
        Conn& c = conns[fd];
        if (c.eof && c.out.empty() && !c.receiving) ring.get(IORING_OP_CLOSE, fd, nullptr, 0, tag(CLOSE, fd));
    };

    accept();
    ring.get(IORING_OP_READ, sfd, &si, sizeof si, tag(SIGNAL, sfd));
    for (bool running = true; running;) {
        ring.enter(1);
        completions += ring.drain([&](const io_uring_cqe& cq) {
            Op op = Op(cq.user_data >> 32);
            int fd = (int)cq.user_data, res = cq.res;
            bool more = cq.flags & IORING_CQE_F_MORE;          // is the request still active?
            switch (op) {
            case ACCEPT:
                if (!more) accept();
                if (res < 0) { fprintf(stderr, "accept: %s\n", strerror(-res)); break; }
                conns[res] = Conn{};
                accepted++;
                recv(res);
                break;
            case RECV: {
                Conn& c = conns[fd];
                c.receiving = more;
                if (res > 0) {
                    in += res;
                    unsigned short bid = cq.flags >> IORING_CQE_BUFFER_SHIFT;
                    c.out.push_back({bid, res, 0});
                    if (c.out.size() == 1) send(fd);           // one send at a time keeps the order
                    if (!more) recv(fd);
                } else if (res == -ENOBUFS) {
                    nobufs++;
                    starved.push_back(fd);                     // try again when a buffer is back
                } else {
                    c.eof = true;
                    maybe_close(fd);
                }
                break;
            }
            case SEND: {
                Conn& c = conns[fd];
                Piece& p = c.out.front();
                if (res < 0) {                                 // the peer is gone
                    for (auto& q : c.out) pool.give(q.bid);
                    c.out.clear();
                    c.eof = true;
                    shutdown(fd, SHUT_RDWR);                   // ends the multishot recv
                    maybe_close(fd);
                    break;
                }
                out += res;
                p.off += res;
                if (p.off == p.len) {
                    pool.give(p.bid);
                    c.out.pop_front();
                }
                if (!c.out.empty()) send(fd);
                else maybe_close(fd);
                break;
            }
            case CLOSE:
                closed++;
                break;
            case SIGNAL:
                running = false;
                break;
            }
        });
        std::vector<int> again;
        again.swap(starved);
        for (int fd : again) {                                 // wait until our own data is out
            if (conns[fd].eof) maybe_close(fd);
            else if (conns[fd].out.empty()) recv(fd);
            else starved.push_back(fd);
        }
    }
    printf("multi: accepted %ld, closed %ld, bytes in %lld, out %lld\n", accepted, closed, in, out);
    printf("multi: completions %ld, io_uring_enter calls %ld, recv requests %ld, out of buffers %ld\n",
           completions, ring.enters, armed, nobufs);
    return 0;
}
```

- One accept request for all connections, one recv request per connection.
- The kernel picks a buffer from the pool, and its number is in the upper 16 bits of `cqe.flags`.
- Without `IORING_CQE_F_MORE` the request has ended and must be submitted again.

---

## Run the multishot server

```sh
g++ -std=c++17 -O2 -Wall -o multi multi.cpp
./multi 5602 &
./load 5602 200 100 512
kill -TERM %1
```

```output
$ ./load 5602 200 100 512
load: 200 clients x 100 round trips of 512 bytes
load: connected 200, round trips 20000, bytes echoed 10240000, wrong bytes 0
load: 0.26 s, 75802 round trips/s, latency p50 2290 us, p99 3634 us, max 3875 us

$ kill -TERM %1
multi: accepted 200, closed 200, bytes in 10240000, out 10240000
multi: completions 40601, io_uring_enter calls 1575, recv requests 200, out of buffers 0

$ ./multi 5602 8 &

$ ./load 5602 50 20 512
load: 50 clients x 20 round trips of 512 bytes
load: connected 50, round trips 1000, bytes echoed 512000, wrong bytes 0
load: 0.02 s, 47598 round trips/s, latency p50 724 us, p99 1454 us, max 1531 us

$ kill -TERM %1
multi: accepted 50, closed 50, bytes in 512000, out 512000
multi: completions 4199, io_uring_enter calls 505, recv requests 2098, out of buffers 2048
```

- 200 recv requests for 20000 messages.
- With only 8 buffers, recv ends with ENOBUFS about 2000 times. No data is lost, it is only submitted again.

---

## Count the system calls

100 connections, 10000 round trips: the epoll server, then `echo`, then `multi`.

```output
$ strace -f -c -o trace.txt ./server 5600 &

$ head -7 trace.txt
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 49.39    0.365169          18     20104     10000 read
 48.31    0.357202          35     10000           sendto
  0.97    0.007197          69       104           epoll_wait
  0.80    0.005944          55       108           close
  0.13    0.000985           9       101         1 accept4

$ strace -f -c -o trace.txt ./echo 5601 &

$ head -7 trace.txt
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 96.62    0.104551         127       823           io_uring_enter
  1.55    0.001673          45        37           brk
  0.77    0.000836          33        25           mmap
  0.31    0.000338          67         5           close
  0.12    0.000130          21         6           fstat

$ strace -f -c -o trace.txt ./multi 5602 &

$ head -7 trace.txt
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ------------------
 92.57    0.097685          83      1172           io_uring_enter
  5.52    0.005822          20       290           brk
  0.88    0.000929         464         2           munmap
  0.46    0.000489          18        27           mmap
  0.11    0.000114          19         6           mprotect
```

- epoll: about 30000 calls. echo: 823 calls to `io_uring_enter`.
- strace makes every system call very slow, so do not use these runs for timing.

---

## Speed

```output
$ ./load PORT CLIENTS ROUNDS 512      # 1 x 10000 and 100 x 500 round trips
./server     1 clients  load: 1.53 s, 6549 round trips/s, latency p50 149 us, p99 564 us, max 4766 us
./server     1 clients  load: 1.23 s, 8114 round trips/s, latency p50 85 us, p99 507 us, max 3606 us
./server     1 clients  load: 1.06 s, 9419 round trips/s, latency p50 77 us, p99 447 us, max 3363 us
./server   100 clients  load: 0.65 s, 77177 round trips/s, latency p50 1207 us, p99 2111 us, max 3776 us
./server   100 clients  load: 0.66 s, 75662 round trips/s, latency p50 1201 us, p99 2638 us, max 5135 us
./server   100 clients  load: 0.64 s, 77785 round trips/s, latency p50 1185 us, p99 2218 us, max 3442 us
./echo       1 clients  load: 0.99 s, 10127 round trips/s, latency p50 74 us, p99 352 us, max 3375 us
./echo       1 clients  load: 1.26 s, 7945 round trips/s, latency p50 87 us, p99 514 us, max 3709 us
./echo       1 clients  load: 1.50 s, 6655 round trips/s, latency p50 148 us, p99 485 us, max 3709 us
./echo     100 clients  load: 0.77 s, 64960 round trips/s, latency p50 1264 us, p99 4464 us, max 9703 us
./echo     100 clients  load: 0.81 s, 61467 round trips/s, latency p50 1329 us, p99 3851 us, max 6440 us
./echo     100 clients  load: 0.66 s, 76169 round trips/s, latency p50 1203 us, p99 3323 us, max 5175 us
./multi      1 clients  load: 1.52 s, 6577 round trips/s, latency p50 147 us, p99 713 us, max 5489 us
./multi      1 clients  load: 1.51 s, 6606 round trips/s, latency p50 149 us, p99 508 us, max 10537 us
./multi      1 clients  load: 1.46 s, 6851 round trips/s, latency p50 147 us, p99 464 us, max 6905 us
./multi    100 clients  load: 0.68 s, 73276 round trips/s, latency p50 1216 us, p99 3224 us, max 5089 us
./multi    100 clients  load: 0.69 s, 72000 round trips/s, latency p50 1228 us, p99 3432 us, max 7165 us
./multi    100 clients  load: 0.65 s, 77120 round trips/s, latency p50 1211 us, p99 2448 us, max 4645 us
```

- Measured on a small VPS, client and server on the same two CPUs. Runs vary.
- Fewer system calls, but no higher speed here: the network stack does the same work for every message.
- Do not use thousands of connections on a machine with a connection-tracking firewall: closed connections stay in its table for a while, and when it is full (5632 entries on this VPS), new connections are dropped for every program.

---

## Cheat sheet

- `io_uring_setup`, two `mmap` calls, then `io_uring_enter` to submit and wait.
- Completions arrive in any order: identify them with `user_data`.
- `res < 0` is `-errno`. The variable `errno` is not used for requests.
- A buffer belongs to the kernel until its completion.
- Handle partial sends, as with `send()`.
- Multishot: check `IORING_CQE_F_MORE` on every completion.
- Buffer ring: give buffers back, and handle `-ENOBUFS`.
- One thread per ring: `IORING_SETUP_SINGLE_ISSUER | IORING_SETUP_DEFER_TASKRUN`.
- Keep a fallback to epoll, and measure your own case.

Next: **rust10_async_basics**, async Rust basics.
