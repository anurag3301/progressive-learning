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
