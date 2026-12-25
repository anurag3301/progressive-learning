// server.cpp: HTTP/1.1 on top of the net04 epoll server (net05).
// usage: ./server [port] [naive] [timeout in seconds]
//   naive  treat every read() as exactly one request: the classic framing bug
#include "http.h"
#include "unique_fd.h"
#include <arpa/inet.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <signal.h>
#include <sys/epoll.h>
#include <sys/signalfd.h>
#include <sys/socket.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <fstream>
#include <sstream>
#include <unordered_map>

struct Conn {
    UniqueFd fd;
    std::string in;             // received, not parsed yet
    std::string out;            // responses, not sent yet
    size_t off = 0;             // how much of `out` is sent
    bool closing = false;       // close as soon as `out` is empty
    uint32_t events = EPOLLIN;
    time_t since = 0;           // when we began waiting for the current request
    size_t pending() const { return out.size() - off; }
};

static bool naive = false;
static long n_conns = 0, n_requests = 0, n_errors = 0, n_timeouts = 0;
static constexpr size_t HIGH = 1 << 20;   // stop reading above 1 MiB of unsent output

static time_t now() {
    timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec;
}
[[noreturn]] static void die(const char* what) { perror(what); exit(1); }

static const char* reason(int s) {
    switch (s) {
        case 200: return "OK";
        case 400: return "Bad Request";
        case 404: return "Not Found";
        case 405: return "Method Not Allowed";
        case 413: return "Content Too Large";
        case 431: return "Request Header Fields Too Large";
        case 501: return "Not Implemented";
        case 505: return "HTTP Version Not Supported";
    }
    return "Unknown";
}

static void respond(Conn& c, int status, std::string_view body, bool head_only = false,
                    const char* extra = "") {
    char date[64];
    time_t t = time(nullptr);
    strftime(date, sizeof date, "%a, %d %b %Y %H:%M:%S GMT", gmtime(&t));
    c.out += "HTTP/1.1 " + std::to_string(status) + " " + reason(status) + "\r\n";
    c.out += std::string("Date: ") + date + "\r\n";
    c.out += "Content-Type: text/plain\r\n";
    c.out += "Content-Length: " + std::to_string(body.size()) + "\r\n";
    c.out += extra;
    if (c.closing) c.out += "Connection: close\r\n";
    c.out += "\r\n";
    if (!head_only) c.out += body;
}

// "n%6Fte.txt" -> "www/note.txt"; false for bad escapes, NUL bytes and ".." segments
static bool file_path(std::string_view enc, std::string& path) {
    std::string p;
    for (size_t i = 0; i < enc.size(); i++) {
        if (enc[i] != '%') { p += enc[i]; continue; }
        size_t v = 0;
        if (i + 2 >= enc.size() || !number(enc.substr(i + 1, 2), 16, v) || v == 0) return false;
        p += char(v);
        i += 2;
    }
    std::stringstream segs(p);                       // check AFTER decoding
    for (std::string s; std::getline(segs, s, '/');)
        if (s == "..") return false;
    path = "www/" + p;
    return true;
}

static void handle(Conn& c, const Request& r) {
    n_requests++;
    if (!r.keep_alive) c.closing = true;
    bool head = r.method == "HEAD", get = r.method == "GET" || head;
    if (!get && r.method != "POST") return respond(c, 501, "method not implemented\n");
    std::string_view path = std::string_view(r.target).substr(0, r.target.find('?'));
    if (path == "/echo") {
        if (get) return respond(c, 405, "use POST\n", head, "Allow: POST\r\n");
        return respond(c, 200, r.body);
    }
    if (!get) return respond(c, 405, "use GET\n", false, "Allow: GET, HEAD\r\n");
    if (path == "/hello") return respond(c, 200, "hello\n", head);
    std::string file;
    if (path.substr(0, 7) == "/files/" && file_path(path.substr(7), file)) {
        std::ifstream f(file, std::ios::binary);     // small files only: this blocks the loop
        std::stringstream data;
        if (f && data << f.rdbuf()) return respond(c, 200, data.str(), head);
    }
    respond(c, 404, "not found\n", head);
}

// Answer every complete request in the buffer; keep the unfinished rest.
static void process(Conn& c) {
    while (!c.closing && !c.in.empty()) {
        Request r;
        Result res = parse(c.in, r);
        if (naive && res.state == Result::NeedMore) res = fail(400);   // BUG on purpose
        if (res.state == Result::NeedMore) return;
        if (res.state == Result::Error) {            // framing is lost: answer, then close
            n_errors++;
            c.closing = true;
            return respond(c, res.status, "bad request\n");
        }
        handle(c, r);
        c.since = now();
        if (naive) c.in.clear();                     // BUG on purpose: drops request 2
        else c.in.erase(0, res.used);
    }
}

static bool flush(Conn& c) {                         // as in net04: send may be partial
    while (c.pending() > 0) {
        ssize_t n = send(c.fd.get(), c.out.data() + c.off, c.pending(), MSG_NOSIGNAL);
        if (n < 0 && errno == EINTR) continue;
        if (n < 0) return errno == EAGAIN;
        c.off += n;
    }
    c.out.clear();
    c.off = 0;
    return true;
}

// Read, parse, answer, send. false = close this connection now.
static bool on_event(Conn& c, uint32_t ev) {
    if (ev & EPOLLERR) return false;
    char buf[16 * 1024];
    while ((ev & (EPOLLIN | EPOLLHUP)) && !c.closing && c.pending() < HIGH) {
        ssize_t n = read(c.fd.get(), buf, sizeof buf);
        if (n < 0 && errno == EINTR) continue;
        if (n < 0 && errno == EAGAIN) break;
        if (n < 0) return false;
        if (n == 0) c.closing = true;                // the peer is done sending
        c.in.append(buf, n);
        process(c);
    }
    return flush(c) && !(c.closing && c.pending() == 0);
}

int main(int argc, char** argv) {
    int port = argc > 1 ? atoi(argv[1]) : 8080, timeout = 10;
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "naive")) naive = true;
        else timeout = atoi(argv[i]);
    }

    sigset_t mask;
    sigemptyset(&mask);
    sigaddset(&mask, SIGTERM);
    sigaddset(&mask, SIGINT);
    sigprocmask(SIG_BLOCK, &mask, nullptr);
    UniqueFd sfd(signalfd(-1, &mask, SFD_NONBLOCK | SFD_CLOEXEC));
    UniqueFd lfd(socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0));
    int one = 1;
    setsockopt(lfd.get(), SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(lfd.get(), (sockaddr*)&addr, sizeof addr) < 0) die("bind");
    if (listen(lfd.get(), SOMAXCONN) < 0) die("listen");
    UniqueFd ep(epoll_create1(EPOLL_CLOEXEC));
    auto watch = [&](int op, int fd, uint32_t events) {
        epoll_event ev{};
        ev.events = events;
        ev.data.fd = fd;
        if (epoll_ctl(ep.get(), op, fd, &ev) < 0) die("epoll_ctl");
    };
    watch(EPOLL_CTL_ADD, lfd.get(), EPOLLIN);
    watch(EPOLL_CTL_ADD, sfd.get(), EPOLLIN);

    std::unordered_map<int, Conn> conns;
    epoll_event evs[256];
    for (bool running = true; running;) {
        int n = epoll_wait(ep.get(), evs, 256, 1000);         // wake up at least once a second
        for (int i = 0; i < n; i++) {
            int fd = evs[i].data.fd;
            if (fd == sfd.get()) { running = false; continue; }
            if (fd == lfd.get()) {
                int s;
                while ((s = accept4(fd, nullptr, nullptr, SOCK_NONBLOCK | SOCK_CLOEXEC)) >= 0) {
                    setsockopt(s, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
                    conns[s].fd.reset(s);
                    conns[s].since = now();
                    watch(EPOLL_CTL_ADD, s, EPOLLIN);
                    n_conns++;
                }
                continue;
            }
            auto it = conns.find(fd);
            if (it == conns.end()) continue;
            Conn& c = it->second;
            if (!on_event(c, evs[i].events)) { conns.erase(it); continue; }
            uint32_t want = (!c.closing && c.pending() < HIGH ? EPOLLIN : 0u) |
                            (c.pending() > 0 ? EPOLLOUT : 0u);
            if (want != c.events) watch(EPOLL_CTL_MOD, fd, c.events = want);
        }
        // every request must be complete within `timeout` seconds, or the connection goes
        for (auto it = conns.begin(); it != conns.end();) {
            if (now() - it->second.since > timeout) { it = conns.erase(it); n_timeouts++; }
            else ++it;
        }
    }
    printf("server: connections %ld, requests %ld, parse errors %ld, timeouts %ld\n",
           n_conns, n_requests, n_errors, n_timeouts);
}
