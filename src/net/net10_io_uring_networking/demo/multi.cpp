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
