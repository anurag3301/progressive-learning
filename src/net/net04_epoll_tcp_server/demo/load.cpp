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
