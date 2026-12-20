<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

Linux with g++ (C++17) and strace. These outputs come from a small VPS: Ubuntu 24.04, kernel 6.8, **g++ 13.3**, 2 vCPU Xeon E5-2680 v4, all over loopback. Timings vary from run to run.

Three files: `unique_fd.h` (copied from cpp10), `server.cpp` and `load.cpp`.

```sh
uname -r
g++ --version | head -1
mkdir -p out
g++ -std=c++17 -O2 -Wall -Wextra -o server server.cpp
g++ -std=c++17 -O2 -Wall -Wextra -o load load.cpp
```

```output
6.8.0-31-generic
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

---

## unique_fd.h: one owner per descriptor

The move-only `UniqueFd` from cpp10, unchanged. Every socket, the epoll instance and the signalfd are owned by one.

```cpp unique_fd.h
// unique_fd.h: a move-only owner of one POSIX file descriptor (cpp10).
#pragma once
#include <cerrno>
#include <system_error>
#include <utility>
#include <fcntl.h>
#include <unistd.h>

class UniqueFd {
public:
    UniqueFd() noexcept = default;                       // empty: owns nothing
    explicit UniqueFd(int fd) noexcept : fd_(fd) {}      // adopt an fd we own

    UniqueFd(const UniqueFd&) = delete;                  // one owner only
    UniqueFd& operator=(const UniqueFd&) = delete;

    UniqueFd(UniqueFd&& o) noexcept : fd_(o.release()) {}
    UniqueFd& operator=(UniqueFd&& o) noexcept {
        reset(o.release());                              // safe for self-move too
        return *this;
    }
    ~UniqueFd() { reset(); }

    int get() const noexcept { return fd_; }
    explicit operator bool() const noexcept { return fd_ >= 0; }

    [[nodiscard]] int release() noexcept {               // give up ownership
        return std::exchange(fd_, -1);
    }
    void reset(int fd = -1) noexcept {                   // close the old one
        int old = std::exchange(fd_, fd);
        if (old >= 0) ::close(old);                      // errors ignored here
    }
    int close() noexcept {                               // close and report
        int r = ::close(release());
        return r == 0 ? 0 : errno;
    }
    friend void swap(UniqueFd& a, UniqueFd& b) noexcept {
        std::swap(a.fd_, b.fd_);
    }

private:
    int fd_ = -1;                                        // 0 is a valid fd!
};

// Factories: the only places that call the raw syscalls.
inline UniqueFd open_fd(const char* path, int flags, mode_t mode = 0644) {
    int fd = ::open(path, flags | O_CLOEXEC, mode);
    if (fd < 0) throw std::system_error(errno, std::generic_category(), path);
    return UniqueFd(fd);
}

struct Pipe { UniqueFd read, write; };

inline Pipe make_pipe() {
    int p[2];
    if (::pipe2(p, O_CLOEXEC) < 0)
        throw std::system_error(errno, std::generic_category(), "pipe2");
    return {UniqueFd(p[0]), UniqueFd(p[1])};
}
```

---

## server.cpp: the epoll echo server

- Every socket is non-blocking (`SOCK_NONBLOCK`, `accept4`), and `accept`/`read` loop until `EAGAIN`.
- Each `Conn` keeps the bytes it still owes; `send` may be partial, so `flush` keeps the rest and the loop asks for `EPOLLOUT` only while bytes are pending.
- Above 1 MiB pending, the server stops reading from that client (backpressure). `naive` and `tiny` switch on the bug and a 4096-byte send buffer.

```cpp server.cpp
// server.cpp: a non-blocking TCP echo server on epoll (net04).
// usage: ./server [port] [naive] [tiny]
//   naive  treat every send() as complete: the classic partial-write bug
//   tiny   SO_SNDBUF = 4096 on each connection, so partial writes happen often
// SIGINT/SIGTERM arrive through a signalfd: the server prints its counters and exits.
#include "unique_fd.h"
#include <arpa/inet.h>
#include <netinet/in.h>
#include <signal.h>
#include <sys/epoll.h>
#include <sys/resource.h>
#include <sys/signalfd.h>
#include <sys/socket.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <unordered_map>

struct Conn {
    UniqueFd fd;
    std::string out;          // bytes read, not yet sent back
    size_t off = 0;           // how much of `out` is already sent
    bool reading = true;      // want EPOLLIN (off while too much is pending)
    uint32_t events = EPOLLIN;  // what is registered with epoll right now
    bool eof = false;         // the peer closed its side: close once `out` is sent
    size_t pending() const { return out.size() - off; }
};

struct Stats {
    long accepted = 0, closed = 0, open = 0, max_open = 0, waits = 0, reads = 0;
    long sends = 0, short_sends = 0, eagain = 0, out_wakeups = 0, paused = 0;
    long long in = 0, out = 0, dropped = 0;
    size_t max_pending = 0;
};

static constexpr size_t HIGH = 1 << 20;   // pause reading above 1 MiB pending
static constexpr size_t LOW = HIGH / 4;   // resume below 256 KiB
static bool naive = false, tiny = false;
static Stats st;

[[noreturn]] static void die(const char* what) { perror(what); exit(1); }

static void watch(int ep, int op, int fd, uint32_t events) {
    epoll_event ev{};
    ev.events = events;
    ev.data.fd = fd;
    if (epoll_ctl(ep, op, fd, &ev) < 0) die("epoll_ctl");
}

static void update(int ep, Conn& c) {     // level-triggered: ask only for what we need
    uint32_t want = (c.reading ? EPOLLIN : 0u) | (c.pending() > 0 ? EPOLLOUT : 0u);
    if (want != c.events) {
        c.events = want;
        watch(ep, EPOLL_CTL_MOD, c.fd.get(), want);
    }
}

// Send as much of c.out as the kernel takes. false = the connection is dead.
static bool flush(Conn& c) {
    while (c.pending() > 0) {
        ssize_t n = send(c.fd.get(), c.out.data() + c.off, c.pending(), MSG_NOSIGNAL);
        st.sends++;
        if (n < 0) {
            if (errno == EINTR) continue;
            if (errno == EAGAIN) { st.eagain++; break; }   // socket buffer full: wait
            return false;                                  // EPIPE, ECONNRESET, ...
        }
        st.out += n;
        if ((size_t)n < c.pending()) {
            st.short_sends++;
            if (naive) {                                   // BUG on purpose: "it was all sent"
                st.dropped += c.pending() - n;
                c.off = c.out.size();
                break;
            }
        }
        c.off += n;
    }
    if (c.pending() == 0) { c.out.clear(); c.off = 0; }
    return true;
}

// Read until EAGAIN (or until too much is pending). false = the connection is dead.
static bool drain(Conn& c) {
    char buf[64 * 1024];
    while (c.reading && !c.eof) {
        ssize_t n = read(c.fd.get(), buf, sizeof buf);
        st.reads++;
        if (n > 0) {
            st.in += n;
            c.out.append(buf, n);
            st.max_pending = std::max(st.max_pending, c.pending());
            if (c.pending() > HIGH) { c.reading = false; st.paused++; }   // backpressure
        } else if (n == 0) {
            c.eof = true;                                  // peer sent FIN
        } else if (errno == EINTR) {
            continue;
        } else if (errno == EAGAIN) {
            break;                                         // nothing more for now
        } else {
            return false;
        }
    }
    return true;
}

int main(int argc, char** argv) {
    int port = argc > 1 ? atoi(argv[1]) : 5600;
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "naive")) naive = true;
        if (!strcmp(argv[i], "tiny")) tiny = true;
    }
    setvbuf(stdout, nullptr, _IOLBF, 0);

    // signals as a file descriptor: block them, then read them from epoll
    sigset_t mask;
    sigemptyset(&mask);
    sigaddset(&mask, SIGINT);
    sigaddset(&mask, SIGTERM);
    sigprocmask(SIG_BLOCK, &mask, nullptr);
    UniqueFd sfd(signalfd(-1, &mask, SFD_NONBLOCK | SFD_CLOEXEC));

    UniqueFd lfd(socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0));
    if (!lfd) die("socket");
    int one = 1;
    setsockopt(lfd.get(), SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(lfd.get(), (sockaddr*)&addr, sizeof addr) < 0) die("bind");
    if (listen(lfd.get(), SOMAXCONN) < 0) die("listen");

    UniqueFd ep(epoll_create1(EPOLL_CLOEXEC));
    watch(ep.get(), EPOLL_CTL_ADD, lfd.get(), EPOLLIN);
    watch(ep.get(), EPOLL_CTL_ADD, sfd.get(), EPOLLIN);
    rlimit rl;
    getrlimit(RLIMIT_NOFILE, &rl);
    printf("server: port %d, fd limit %ld%s%s\n", port, (long)rl.rlim_cur,
           naive ? ", NAIVE sends" : "", tiny ? ", SO_SNDBUF 4096" : "");

    std::unordered_map<int, Conn> conns;
    epoll_event evs[256];
    for (bool running = true; running;) {
        int n = epoll_wait(ep.get(), evs, 256, -1);
        st.waits++;
        if (n < 0) { if (errno == EINTR) continue; die("epoll_wait"); }
        for (int i = 0; i < n; i++) {
            int fd = evs[i].data.fd;
            if (fd == sfd.get()) { running = false; continue; }
            if (fd == lfd.get()) {                         // new connections: accept them all
                for (;;) {
                    int c = accept4(lfd.get(), nullptr, nullptr, SOCK_NONBLOCK | SOCK_CLOEXEC);
                    if (c < 0) {
                        if (errno != EAGAIN && errno != EINTR) perror("accept4");   // EMFILE...
                        break;
                    }
                    if (tiny) {
                        int sz = 4096;
                        setsockopt(c, SOL_SOCKET, SO_SNDBUF, &sz, sizeof sz);
                    }
                    conns[c].fd.reset(c);
                    watch(ep.get(), EPOLL_CTL_ADD, c, EPOLLIN);
                    st.accepted++;
                    st.max_open = std::max(st.max_open, ++st.open);
                }
                continue;
            }
            auto it = conns.find(fd);
            if (it == conns.end()) continue;
            Conn& c = it->second;
            if (evs[i].events & EPOLLOUT) st.out_wakeups++;
            bool ok = !(evs[i].events & EPOLLERR);
            if (ok && (evs[i].events & (EPOLLIN | EPOLLHUP))) ok = drain(c);
            if (ok) ok = flush(c);
            if (ok && !c.reading && c.pending() < LOW) c.reading = true;      // resume
            if (!ok || (c.eof && c.pending() == 0)) {
                conns.erase(it);                           // ~UniqueFd closes; epoll forgets it
                st.closed++;
                st.open--;
                continue;
            }
            if (c.eof) c.reading = false;
            update(ep.get(), c);                           // EPOLLOUT only while data is pending
        }
    }
    printf("server: accepted %ld, closed %ld, max open %ld, epoll_wait calls %ld\n",
           st.accepted, st.closed, st.max_open, st.waits);
    printf("server: bytes in %lld, out %lld, reads %ld, sends %ld\n", st.in, st.out, st.reads, st.sends);
    printf("server: short sends %ld, EAGAIN %ld, EPOLLOUT wakeups %ld, reads paused %ld, max pending %zu\n",
           st.short_sends, st.eagain, st.out_wakeups, st.paused, st.max_pending);
    if (naive) printf("server: bytes dropped by naive sends %lld\n", st.dropped);
    return 0;
}
```

---

## load.cpp: a non-blocking load tester

Non-blocking `connect` (`EINPROGRESS`, then `SO_ERROR`), one epoll loop, every echoed byte checked against a pattern, latency per round trip, and a stall report after 3 s of silence. `slow` mode: one blocking client that reads only after 1 s.

```cpp load.cpp
// load.cpp: load-test the echo server (net04).
//   ./load PORT CLIENTS ROUNDS SIZE   CLIENTS connections at once, each sends SIZE bytes,
//                                     waits for the same SIZE bytes back (checked), ROUNDS times
//   ./load PORT slow MIB              one client sends MIB MiB but starts reading only
//                                     after 1 s: the server has to buffer and back off
// The client side is non-blocking and runs on one epoll loop too.
#include "unique_fd.h"
#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/epoll.h>
#include <sys/socket.h>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <thread>
#include <vector>

using Clock = std::chrono::steady_clock;

static unsigned char pattern(long id, long round, long k) { return (unsigned char)(id * 31 + round * 7 + k); }

static sockaddr_in server_addr(int port) {
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    return a;
}

struct Client {
    UniqueFd fd;
    long id = 0, round = 0, sent = 0, got = 0;
    bool connected = false, done = false;
    Clock::time_point t0;
};

static int slow(int port, long mib) {
    UniqueFd fd(socket(AF_INET, SOCK_STREAM | SOCK_CLOEXEC, 0));      // blocking, two threads
    sockaddr_in a = server_addr(port);
    if (connect(fd.get(), (sockaddr*)&a, sizeof a) < 0) { perror("connect"); return 1; }
    const long total = mib << 20;
    auto t0 = Clock::now();
    std::thread writer([&] {
        std::vector<unsigned char> buf(64 * 1024);
        for (long off = 0; off < total;) {
            long n = std::min<long>(buf.size(), total - off);
            for (long k = 0; k < n; k++) buf[k] = pattern(0, 0, off + k);
            ssize_t w = send(fd.get(), buf.data(), n, MSG_NOSIGNAL);   // blocks while full
            if (w < 0) { perror("send"); return; }
            off += w;
        }
        shutdown(fd.get(), SHUT_WR);                                   // FIN: no more data
    });
    std::this_thread::sleep_for(std::chrono::seconds(1));              // a slow reader
    std::vector<unsigned char> buf(64 * 1024);
    long got = 0, bad = 0;
    for (;;) {
        ssize_t n = read(fd.get(), buf.data(), buf.size());
        if (n <= 0) break;
        for (long k = 0; k < n; k++) bad += buf[k] != pattern(0, 0, got + k);
        got += n;
    }
    writer.join();
    double s = std::chrono::duration<double>(Clock::now() - t0).count();
    printf("slow: sent %ld MiB, started reading after 1 s, got %ld bytes back, %ld wrong, %.2f s\n",
           mib, got, bad, s);
    return got == total && bad == 0 ? 0 : 2;
}

int main(int argc, char** argv) {
    int port = argc > 1 ? atoi(argv[1]) : 5600;
    if (argc > 2 && !strcmp(argv[2], "slow")) return slow(port, argc > 3 ? atol(argv[3]) : 16);
    long nclients = argc > 2 ? atol(argv[2]) : 100;
    long rounds = argc > 3 ? atol(argv[3]) : 10;
    long size = argc > 4 ? atol(argv[4]) : 512;
    setvbuf(stdout, nullptr, _IOLBF, 0);
    printf("load: %ld clients x %ld round trips of %ld bytes\n", nclients, rounds, size);

    UniqueFd ep(epoll_create1(EPOLL_CLOEXEC));
    std::vector<Client> cl(nclients);
    sockaddr_in a = server_addr(port);
    auto start = Clock::now();
    for (long i = 0; i < nclients; i++) {
        cl[i].id = i;
        cl[i].fd.reset(socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0));
        if (!cl[i].fd) { perror("socket"); return 1; }
        if (connect(cl[i].fd.get(), (sockaddr*)&a, sizeof a) < 0 && errno != EINPROGRESS) {
            perror("connect");
            return 1;
        }
        epoll_event ev{};
        ev.events = EPOLLIN | EPOLLOUT;          // EPOLLOUT = connected / room to send
        ev.data.u64 = i;
        epoll_ctl(ep.get(), EPOLL_CTL_ADD, cl[i].fd.get(), &ev);
    }

    std::vector<double> lat;                     // microseconds per round trip
    lat.reserve(nclients * rounds);
    std::vector<unsigned char> buf(std::max<long>(size, 64 * 1024));
    long connected = 0, finished = 0, bad = 0;
    long long echoed = 0;
    epoll_event evs[256];
    while (finished < nclients) {
        int n = epoll_wait(ep.get(), evs, 256, 3000);
        if (n == 0) {                            // nothing for 3 s: something is lost
            long waiting = 0;
            long long missing = 0;
            for (auto& c : cl)
                if (!c.done && c.sent == size) { waiting++; missing += size - c.got; }
            printf("load: STALLED for 3 s: %zu of %ld round trips done, %ld clients waiting for %lld missing bytes\n",
                   lat.size(), nclients * rounds, waiting, missing);
            return 2;
        }
        for (int e = 0; e < n; e++) {
            Client& c = cl[evs[e].data.u64];
            int fd = c.fd.get();
            if (!c.connected) {
                int err = 0;
                socklen_t len = sizeof err;
                getsockopt(fd, SOL_SOCKET, SO_ERROR, &err, &len);
                if (err) { fprintf(stderr, "connect: %s\n", strerror(err)); return 1; }
                c.connected = true;
                connected++;
                c.t0 = Clock::now();
            }
            if ((evs[e].events & EPOLLOUT) && c.sent < size) {
                for (long k = c.sent; k < size; k++) buf[k - c.sent] = pattern(c.id, c.round, k);
                ssize_t w = send(fd, buf.data(), size - c.sent, MSG_NOSIGNAL);
                if (w > 0) c.sent += w;
                if (c.sent == size) {            // whole message out: only wait for the echo
                    epoll_event ev{};
                    ev.events = EPOLLIN;
                    ev.data.u64 = c.id;
                    epoll_ctl(ep.get(), EPOLL_CTL_MOD, fd, &ev);
                }
            }
            if (evs[e].events & EPOLLIN) {
                ssize_t r = read(fd, buf.data(), buf.size());
                if (r <= 0) { if (r < 0 && errno == EAGAIN) continue; fprintf(stderr, "server closed early\n"); return 1; }
                for (long k = 0; k < r; k++) bad += buf[k] != pattern(c.id, c.round, c.got + k);
                c.got += r;
                echoed += r;
                if (c.got == size) {             // one round trip complete
                    auto now = Clock::now();
                    lat.push_back(std::chrono::duration<double, std::micro>(now - c.t0).count());
                    c.t0 = now;
                    c.sent = c.got = 0;
                    if (++c.round == rounds) {
                        c.done = true;
                        finished++;
                        c.fd.reset();            // close: the server sees EOF
                        continue;
                    }
                    epoll_event ev{};
                    ev.events = EPOLLIN | EPOLLOUT;
                    ev.data.u64 = c.id;
                    epoll_ctl(ep.get(), EPOLL_CTL_MOD, fd, &ev);
                }
            }
        }
    }
    double s = std::chrono::duration<double>(Clock::now() - start).count();
    std::sort(lat.begin(), lat.end());
    auto pct = [&](double p) { return lat[std::min(lat.size() - 1, (size_t)(p * lat.size()))]; };
    printf("load: connected %ld, round trips %zu, bytes echoed %lld, wrong bytes %ld\n",
           connected, lat.size(), echoed, bad);
    printf("load: %.2f s, %.0f round trips/s, latency p50 %.0f us, p99 %.0f us, max %.0f us\n",
           s, lat.size() / s, pct(0.50), pct(0.99), lat.back());
    return bad ? 2 : 0;
}
```

---

## 1000 clients at once

The server runs in the background; `kill -TERM` makes it print its counters (through the signalfd).

```sh
./server 5600 &
./load 5600 1000 20 512
kill -TERM %1
```

```output
load: 1000 clients x 20 round trips of 512 bytes
load: connected 1000, round trips 20000, bytes echoed 10240000, wrong bytes 0
load: 0.39 s, 50694 round trips/s, latency p50 16403 us, p99 27105 us, max 27815 us
server: port 5600, fd limit 1048576
server: accepted 1000, closed 1000, max open 1000, epoll_wait calls 1243
server: bytes in 10240000, out 10240000, reads 41000, sends 20000
server: short sends 0, EAGAIN 0, EPOLLOUT wakeups 0, reads paused 0, max pending 512
```

- Every byte came back; about 50 thousand round trips per second from one thread (measured on a small VPS).
- About 17 events per `epoll_wait` call; 41000 reads = one data read and one `EAGAIN` read per message, plus one end-of-file read per client.
- No short sends: 512-byte messages always fit in the send buffer.
- The fd limit here is 1048576; with the common soft limit of 1024, 1000 clients would hit `EMFILE`.

---

## A client that does not read

```sh
./server 5600 &
./load 5600 slow 16
kill -TERM %1
```

```output
slow: sent 16 MiB, started reading after 1 s, got 16777216 bytes back, 0 wrong, 1.05 s
server: port 5600, fd limit 1048576
server: accepted 1, closed 1, max open 1, epoll_wait calls 20
server: bytes in 16777216, out 16777216, reads 259, sends 20
server: short sends 2, EAGAIN 2, EPOLLOUT wakeups 2, reads paused 14, max pending 1114112
```

- While the client is not reading, `send` returns `EAGAIN` and the bytes pile up in the server.
- Above 1 MiB pending the server pauses reading (14 times here); max pending is 1 MiB plus one 64 KiB read.
- `EPOLLOUT` wakes it when the client reads again; all 16 MiB arrive, 0 wrong.

---

## Partial writes as the normal case

The `tiny` option sets `SO_SNDBUF` to 4096 on each connection; messages are 64 KiB.

```sh
./server 5600 tiny &
./load 5600 50 20 65536
kill -TERM %1
```

```output
load: 50 clients x 20 round trips of 65536 bytes
load: connected 50, round trips 1000, bytes echoed 65536000, wrong bytes 0
load: 0.80 s, 1245 round trips/s, latency p50 11055 us, p99 47385 us, max 49329 us
server: port 5600, fd limit 1048576, SO_SNDBUF 4096
server: accepted 50, closed 50, max open 50, epoll_wait calls 2166
server: bytes in 65536000, out 65536000, reads 2195, sends 6259
server: short sends 2637, EAGAIN 2608, EPOLLOUT wakeups 2562, reads paused 0, max pending 65536
```

- Thousands of short sends and `EAGAIN`s, each continued after an `EPOLLOUT` wake-up.
- The load tester still gets every byte back, in order.

---

## The naive server: fine in a quick test

`naive` treats every `send` as complete and forgets whatever it did not take.

```sh
./server 5600 naive &
./load 5600 1000 20 512
kill -TERM %1
```

```output
load: 1000 clients x 20 round trips of 512 bytes
load: connected 1000, round trips 20000, bytes echoed 10240000, wrong bytes 0
load: 0.38 s, 52961 round trips/s, latency p50 15790 us, p99 25894 us, max 28558 us
server: port 5600, fd limit 1048576, NAIVE sends
server: accepted 1000, closed 1000, max open 1000, epoll_wait calls 1308
server: bytes in 10240000, out 10240000, reads 41000, sends 20000
server: short sends 0, EAGAIN 0, EPOLLOUT wakeups 0, reads paused 0, max pending 512
server: bytes dropped by naive sends 0
```

- Small messages never cause a partial send, so nothing is dropped and every test passes.

---

## The naive server: losing data under load

```sh
./server 5600 naive tiny &
./load 5600 50 20 65536
kill -TERM %1
```

```output
load: 50 clients x 20 round trips of 65536 bytes
load: STALLED for 3 s: 0 of 1000 round trips done, 50 clients waiting for 2344960 missing bytes
server: port 5600, fd limit 1048576, NAIVE sends, SO_SNDBUF 4096
server: accepted 50, closed 50, max open 50, epoll_wait calls 67
server: bytes in 3276800, out 931840, reads 195, sends 56
server: short sends 50, EAGAIN 0, EPOLLOUT wakeups 0, reads paused 0, max pending 65536
server: bytes dropped by naive sends 2344960
```

- Not one round trip completes; the clients wait for bytes that will never come.
- Bytes in = bytes out + bytes dropped (3276800 = 931840 + 2344960), and the server reported no error.
- The fix is the correct `flush`: keep the unsent bytes and wait for `EPOLLOUT`.

---

## What the server asks the kernel

`strace -c` counts system calls (and slows the server down a lot, so ignore the times). Signal the server itself, not strace.

```sh
strace -c -o out/strace.txt ./server 5600 &
./load 5600 200 20 512
pkill -TERM -x server
head -12 out/strace.txt
```

```output
load: 200 clients x 20 round trips of 512 bytes
load: connected 200, round trips 4000, bytes echoed 2048000, wrong bytes 0
load: 1.48 s, 2707 round trips/s, latency p50 67790 us, p99 115496 us, max 117357 us
server: port 5600, fd limit 1048576
server: accepted 200, closed 200, max open 200, epoll_wait calls 23
server: bytes in 2048000, out 2048000, reads 8200, sends 4000
server: short sends 0, EAGAIN 0, EPOLLOUT wakeups 0, reads paused 0, max pending 512
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 50.62    0.128770          32      4000           sendto
 43.16    0.109799          13      8204      4000 read
  2.75    0.006990          33       208           close
  1.09    0.002780         120        23           epoll_wait
  0.86    0.002200          10       201         1 accept4
  0.66    0.001669           8       202           epoll_ctl
  0.35    0.000897          40        22           mmap
  0.15    0.000378         378         1           execve
  0.05    0.000133          26         5           openat
  0.04    0.000105          26         4           write
```

- `send` is the `sendto` system call: one per message.
- The 4000 failed reads are the `EAGAIN` reads that end each drain loop.
- 202 `epoll_ctl` calls: one add per client plus two at startup; no `EPOLLOUT` changes were needed.

---

## Cheat sheet

- One thread, one epoll loop; every socket non-blocking, the listening socket too.
- `accept4(..., SOCK_NONBLOCK | SOCK_CLOEXEC)` and `read` in loops until `EAGAIN`; `read` returning 0 means the peer is done sending.
- `send` can be partial: keep the rest per connection and register `EPOLLOUT` only while bytes are pending (level-triggered `EPOLLOUT` on an idle socket fires forever).
- `MSG_NOSIGNAL` on every `send`, or a disconnecting client kills the server with `SIGPIPE`.
- Bound the per-client buffer: stop reading when too much is pending (backpressure).
- `signalfd` turns SIGTERM into an ordinary event; `UniqueFd` closes every socket on every path.
- Check `ulimit -n` before a thousand clients; more cores need more loops (`SO_REUSEPORT`).

Next: **net05_http_from_scratch**, HTTP from scratch: request lines, headers, keep-alive, tested with curl.
