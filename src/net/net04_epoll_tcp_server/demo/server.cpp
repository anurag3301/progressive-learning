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
