<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

Linux with g++ (C++17) and Python 3. These outputs come from a small VPS: Ubuntu 24.04, kernel 6.8, **g++ 13.3**, Python 3.12, 2 vCPU Xeon E5-2680 v4, all over loopback. Dates and timings vary.

Files: `unique_fd.h` (from cpp10), `http.h`, `server.cpp`, `bench.cpp`, `raw.py`, `std_client.py`, and a file to serve, `www/note.txt`.

```sh
g++ --version | head -1
g++ -std=c++17 -O2 -Wall -Wextra -o server server.cpp
g++ -std=c++17 -O2 -Wall -Wextra -o bench bench.cpp
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

```txt www/note.txt
a small text file
```

---

## http.h: an incremental parser

- `parse()` never touches a socket: it answers **NeedMore**, **Done** (with the bytes used) or **Error** (with a status).
- Strict where it matters: one `Host`, no space before the colon, and exactly one way to find the end of the body.
- Limits: 8 KiB for the head, 1 MiB for the body.

```cpp http.h
// http.h: a small incremental HTTP/1.1 request parser (net05).
// parse() never touches a socket: it looks at the bytes received so far and says
// "need more", "one complete request, used N bytes" or "error, answer with this status".
#pragma once
#include <algorithm>
#include <charconv>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

constexpr size_t MAX_HEAD = 8192;       // request line + headers
constexpr size_t MAX_BODY = 1 << 20;    // 1 MiB

inline bool iequal(std::string_view a, std::string_view b) {   // ASCII, ignoring case
    auto low = [](char c) { return c >= 'A' && c <= 'Z' ? char(c + 32) : c; };
    return a.size() == b.size() &&
           std::equal(a.begin(), a.end(), b.begin(), [&](char x, char y) { return low(x) == low(y); });
}

inline bool is_token(std::string_view s) {                     // RFC 9110 "token"
    return !s.empty() && std::all_of(s.begin(), s.end(), [](char c) {
        return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') ||
               std::string_view("!#$%&'*+-.^_`|~").find(c) != std::string_view::npos;
    });
}

inline std::string_view trim(std::string_view s) {
    while (!s.empty() && (s.front() == ' ' || s.front() == '\t')) s.remove_prefix(1);
    while (!s.empty() && (s.back() == ' ' || s.back() == '\t')) s.remove_suffix(1);
    return s;
}

// The whole string must be a number in this base: no sign, no spaces, no "12abc".
inline bool number(std::string_view s, int base, size_t& out) {
    auto [end, ec] = std::from_chars(s.data(), s.data() + s.size(), out, base);
    return !s.empty() && ec == std::errc() && end == s.data() + s.size();
}

struct Request {
    std::string method, target, body;
    int minor = 1;                                             // HTTP/1.<minor>
    std::vector<std::pair<std::string, std::string>> headers;
    bool keep_alive = true;

    int count(std::string_view name) const {
        return std::count_if(headers.begin(), headers.end(), [&](auto& h) { return iequal(h.first, name); });
    }
    std::string_view get(std::string_view name) const {
        for (auto& [n, v] : headers)
            if (iequal(n, name)) return v;
        return {};
    }
};

struct Result {
    enum { NeedMore, Done, Error } state;
    size_t used = 0;      // Done: bytes this request occupied in the buffer
    int status = 0;       // Error: the status code to answer with
};
inline Result need_more() { return {Result::NeedMore}; }
inline Result done(size_t used) { return {Result::Done, used}; }
inline Result fail(int status) { return {Result::Error, 0, status}; }

// chunked body: <size in hex>\r\n <data>\r\n ... 0\r\n\r\n
inline Result chunked(std::string_view in, size_t pos, std::string& body) {
    for (;;) {
        size_t eol = in.find("\r\n", pos);
        if (eol == in.npos) return in.size() - pos > 1024 ? fail(400) : need_more();
        std::string_view line = in.substr(pos, eol - pos);
        size_t n = 0;
        if (!number(trim(line.substr(0, line.find(';'))), 16, n)) return fail(400);
        if (n > MAX_BODY - body.size()) return fail(413);
        pos = eol + 2;
        if (in.size() < pos + n + 2) return need_more();
        if (in.substr(pos + n, 2) != "\r\n") return fail(400);  // also refuses trailers
        if (n == 0) return done(pos + 2);
        body.append(in.substr(pos, n));
        pos += n + 2;
    }
}

inline Result parse(std::string_view in, Request& r) {
    // 1. the head ends at the first empty line
    size_t end = in.find("\r\n\r\n");
    if (end == in.npos) return in.size() > MAX_HEAD ? fail(431) : need_more();
    if (end > MAX_HEAD) return fail(431);
    std::string_view head = in.substr(0, end);
    if (head.find('\0') != head.npos) return fail(400);

    // 2. request line: METHOD SP TARGET SP VERSION
    size_t eol = std::min(head.find("\r\n"), head.size());
    std::string_view line = head.substr(0, eol);
    size_t s1 = line.find(' '), s2 = line.rfind(' ');
    if (s1 == line.npos || s1 == s2) return fail(400);
    std::string_view method = line.substr(0, s1), version = line.substr(s2 + 1);
    std::string_view target = line.substr(s1 + 1, s2 - s1 - 1);
    if (!is_token(method) || target.empty() || target[0] != '/') return fail(400);
    if (target.find_first_of(" \t\r\n") != target.npos) return fail(400);
    if (version.size() != 8 || version.substr(0, 5) != "HTTP/") return fail(400);
    if (version != "HTTP/1.1" && version != "HTTP/1.0") return fail(505);
    r.method = method;
    r.target = target;
    r.minor = version.back() - '0';

    // 3. header lines: NAME ":" optional-space VALUE optional-space
    for (size_t pos = eol + 2; pos < head.size();) {
        size_t e = std::min(head.find("\r\n", pos), head.size());
        std::string_view h = head.substr(pos, e - pos);
        size_t colon = h.find(':');
        if (colon == h.npos || !is_token(h.substr(0, colon))) return fail(400);
        std::string_view value = trim(h.substr(colon + 1));
        if (value.find_first_of("\r\n") != value.npos) return fail(400);
        r.headers.emplace_back(h.substr(0, colon), value);
        pos = e + 2;
    }
    int hosts = r.count("Host");
    if (hosts > 1 || (r.minor == 1 && hosts == 0)) return fail(400);

    // 4. does the connection survive this request?  (simplified: one option only)
    std::string_view conn = r.get("Connection");
    r.keep_alive = r.minor == 1 ? !iequal(conn, "close") : iequal(conn, "keep-alive");

    // 5. where does the body end? exactly one answer is allowed
    size_t body = end + 4, len = 0;
    int te = r.count("Transfer-Encoding"), cl = r.count("Content-Length");
    if (te + cl > 1) return fail(400);                         // ambiguous: refuse to guess
    if (te) {
        if (!iequal(r.get("Transfer-Encoding"), "chunked")) return fail(501);
        return chunked(in, body, r.body);
    }
    if (cl && !number(r.get("Content-Length"), 10, len)) return fail(400);
    if (len > MAX_BODY) return fail(413);
    if (in.size() - body < len) return need_more();
    r.body = in.substr(body, len);
    return done(body + len);
}
```

---

## unique_fd.h

The move-only file descriptor owner from cpp10, unchanged.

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

## server.cpp: HTTP on the epoll server

- Two buffers per connection: `in` (not parsed yet) and `out` (not sent yet).
- `process()` answers every complete request in `in`, and erases exactly the bytes that request used.
- After a parse error the framing is lost: answer, then close.
- `naive` switches on the bug on purpose; a number sets the time limit for one request.

```cpp server.cpp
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
```

---

## raw.py: exact bytes in, exact bytes out

Lines with `>` are sent, lines with `<` are received, `*` is the state of the connection afterwards.

```python raw.py
# raw.py: send exact bytes to the server and show exactly what comes back (net05).
# usage: python3 raw.py <port> get|split|pipeline|close|post|chunked|files|errors|slow
import socket
import sys
import time

PORT, CASE = int(sys.argv[1]), sys.argv[2]
HOST = b"Host: localhost\r\n"


def talk(pieces, gap=0.1, wait=0.3):
    """Send the pieces with a pause between them; return (reply, server closed?)."""
    s = socket.create_connection(("127.0.0.1", PORT))
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    s.settimeout(wait)
    got, closed = b"", False
    try:
        for i, p in enumerate(pieces):
            if i:
                time.sleep(gap)
            s.sendall(p)
        while not closed:
            d = s.recv(65536)
            got += d
            closed = d == b""
    except socket.timeout:
        pass
    except (ConnectionResetError, BrokenPipeError):
        closed = True
    return got, closed


def show(*pieces):
    for p in pieces:
        print("> " + ascii(p.decode("latin-1")).strip("'"))
    got, closed = talk(pieces)
    for line in got.decode("latin-1").split("\r\n"):
        print("< " + line.replace("\n", "\\n"))
    print("* server closed the connection" if closed else "* connection still open")


def status(label, req):
    got, closed = talk([req])
    line = got.split(b"\r\n")[0].decode()[9:] or "(no reply)"
    print(f"{label:<32} {line:<36} {'closed' if closed else 'open'}")


def get(path, extra=b""):
    return b"GET " + path + b" HTTP/1.1\r\n" + HOST + extra + b"\r\n"


POST = b"POST /echo HTTP/1.1\r\n" + HOST
if CASE == "get":
    show(get(b"/hello"))
elif CASE == "split":
    show(b"GET /hel", b"lo HTTP/1.1\r\nHost: loc", b"alhost\r\n\r\n")
elif CASE == "pipeline":
    show(get(b"/hello") + get(b"/files/note.txt"))
elif CASE == "close":
    show(get(b"/hello", b"Connection: close\r\n"))
elif CASE == "post":
    show(POST + b"Content-Length: 11\r\n\r\n", b"hello ", b"world")
elif CASE == "chunked":
    show(POST + b"Transfer-Encoding: chunked\r\n\r\n", b"6\r\nhello \r\n", b"5\r\nworld\r\n", b"0\r\n\r\n")
elif CASE == "files":
    for path in ("note.txt", "n%6Fte.txt", "../server.cpp", "%2e%2e/server.cpp", "missing.txt"):
        status("/files/" + path, get(b"/files/" + path.encode()))
elif CASE == "errors":
    line = b"GET /hello HTTP/1.1\r\n"
    status("no Host header", line + b"\r\n")
    status("two Host headers", line + HOST + HOST + b"\r\n")
    status("space before the colon", line + b"Host : localhost\r\n\r\n")
    status("folded header line", get(b"/hello", b"X-A: 1\r\n  2\r\n"))
    status("HTTP/2.0 in the request line", b"GET /hello HTTP/2.0\r\n" + HOST + b"\r\n")
    status("9000-byte header", get(b"/hello", b"X-Big: " + b"a" * 9000 + b"\r\n"))
    status("Content-Length: -1", POST + b"Content-Length: -1\r\n\r\n")
    status("Content-Length: 5000000", POST + b"Content-Length: 5000000\r\n\r\n")
    status("two Content-Lengths, 5 and 6", POST + b"Content-Length: 5\r\nContent-Length: 6\r\n\r\nhello")
    status("Content-Length and chunked", POST + b"Content-Length: 5\r\nTransfer-Encoding: chunked\r\n\r\n0\r\n\r\n")
    status("method BREW", b"BREW /hello HTTP/1.1\r\n" + HOST + b"\r\n")
    status("GET on /echo (POST only)", get(b"/echo"))
elif CASE == "slow":
    s = socket.create_connection(("127.0.0.1", PORT))
    s.sendall(b"GET /hello HTTP/1.1\r\n")
    t = time.time()
    try:
        while time.time() - t < 20:
            time.sleep(0.5)
            s.sendall(b"X-Drip: 1\r\n")              # never sends the empty line
        print("still connected after 20 s")
    except OSError as e:
        print(f"one header line every 0.5 s: cut off after {time.time() - t:.1f} s ({type(e).__name__})")
```

---

## A request and its response

- The reply has a status line, headers, an empty line and a body of exactly `Content-Length` bytes.
- The connection stays open afterwards: keep-alive is the default in HTTP/1.1.

```sh
./server 8080 10 &
python3 raw.py 8080 get
```

```output
> GET /hello HTTP/1.1\r\nHost: localhost\r\n\r\n
< HTTP/1.1 200 OK
< Date: Fri, 25 Dec 2026 22:36:12 GMT
< Content-Type: text/plain
< Content-Length: 6
< 
< hello\n
* connection still open
```

---

## One request in three pieces

A read is not a request. The parser says `NeedMore` twice, then `Done`.

```sh
python3 raw.py 8080 split
```

```output
> GET /hel
> lo HTTP/1.1\r\nHost: loc
> alhost\r\n\r\n
< HTTP/1.1 200 OK
< Date: Fri, 25 Dec 2026 22:36:12 GMT
< Content-Type: text/plain
< Content-Length: 6
< 
< hello\n
* connection still open
```

---

## Two requests in one packet

- Pipelining: the answers come back in request order.
- The second status line starts right after `hello\n`: only `Content-Length` separates them.

```sh
python3 raw.py 8080 pipeline
```

```output
> GET /hello HTTP/1.1\r\nHost: localhost\r\n\r\nGET /files/note.txt HTTP/1.1\r\nHost: localhost\r\n\r\n
< HTTP/1.1 200 OK
< Date: Fri, 25 Dec 2026 22:36:13 GMT
< Content-Type: text/plain
< Content-Length: 6
< 
< hello\nHTTP/1.1 200 OK
< Date: Fri, 25 Dec 2026 22:36:13 GMT
< Content-Type: text/plain
< Content-Length: 18
< 
< a small text file\n
* connection still open
```

---

## Bodies: Content-Length and chunked

- Same body, two framings. Chunk sizes are hexadecimal, and a chunk of size 0 ends the body.
- The echo is 11 bytes in both cases: chunk sizes are not part of the content.

```sh
python3 raw.py 8080 post
python3 raw.py 8080 chunked
```

```output
> POST /echo HTTP/1.1\r\nHost: localhost\r\nContent-Length: 11\r\n\r\n
> hello 
> world
< HTTP/1.1 200 OK
< Date: Fri, 25 Dec 2026 22:36:13 GMT
< Content-Type: text/plain
< Content-Length: 11
< 
< hello world
* connection still open
```

```output
> POST /echo HTTP/1.1\r\nHost: localhost\r\nTransfer-Encoding: chunked\r\n\r\n
> 6\r\nhello \r\n
> 5\r\nworld\r\n
> 0\r\n\r\n
< HTTP/1.1 200 OK
< Date: Fri, 25 Dec 2026 22:36:14 GMT
< Content-Type: text/plain
< Content-Length: 11
< 
< hello world
* connection still open
```

---

## Broken requests

- Framing errors get a status and a closed connection.
- 501 and 405 keep the connection open: those requests were well formed.
- `Content-Length` together with chunked is refused, because two programs could disagree about where it ends (request smuggling).

```sh
python3 raw.py 8080 errors
```

```output
no Host header                   400 Bad Request                      closed
two Host headers                 400 Bad Request                      closed
space before the colon           400 Bad Request                      closed
folded header line               400 Bad Request                      closed
HTTP/2.0 in the request line     505 HTTP Version Not Supported       closed
9000-byte header                 431 Request Header Fields Too Large  closed
Content-Length: -1               400 Bad Request                      closed
Content-Length: 5000000          413 Content Too Large                closed
two Content-Lengths, 5 and 6     400 Bad Request                      closed
Content-Length and chunked       400 Bad Request                      closed
method BREW                      501 Not Implemented                  open
GET on /echo (POST only)         405 Method Not Allowed               open
```

---

## Path traversal

Decode the percent escapes once, **then** look for `..`, then open. Both attacks get 404.

```sh
python3 raw.py 8080 files
```

```output
/files/note.txt                  200 OK                               open
/files/n%6Fte.txt                200 OK                               open
/files/../server.cpp             404 Not Found                        open
/files/%2e%2e/server.cpp         404 Not Found                        open
/files/missing.txt               404 Not Found                        open
```

---

## An independent client

Python's `http.client` parses our responses with its own code: five requests over one connection. You can also try `curl -v http://127.0.0.1:8080/hello` (not part of the recorded run).

```python std_client.py
# std_client.py: the same server, driven by Python's own http.client (net05).
# Five requests over one connection; http.client parses our responses independently.
import http.client
import sys

c = http.client.HTTPConnection("127.0.0.1", int(sys.argv[1]))
c.connect()
port = c.sock.getsockname()[1]


def go(method, path, body=None, **kw):
    c.request(method, path, body, **kw)
    r = c.getresponse()
    data = r.read()
    same = c.sock is not None and c.sock.getsockname()[1] == port
    print(f"{method:<4} {path:<15} {r.status} {r.reason}  Content-Length {r.getheader('Content-Length'):<7} "
          f"read {len(data):<7} {'same connection' if same else 'NEW connection'}")
    return data


go("GET", "/hello")
go("HEAD", "/files/note.txt")
go("GET", "/files/note.txt")
big = b"x" * 1_000_000
assert go("POST", "/echo", big) == big
pieces = iter([b"a" * 1000] * 300)
assert go("POST", "/echo", pieces, headers={"Transfer-Encoding": "chunked"}, encode_chunked=True) == b"a" * 300_000
print("all bodies matched")
```

```sh
python3 std_client.py 8080
kill %1
```

```output
GET  /hello          200 OK  Content-Length 6       read 6       same connection
HEAD /files/note.txt 200 OK  Content-Length 18      read 0       same connection
GET  /files/note.txt 200 OK  Content-Length 18      read 18      same connection
POST /echo           200 OK  Content-Length 1000000 read 1000000 same connection
POST /echo           200 OK  Content-Length 300000  read 300000  same connection
all bodies matched
```

---

## The naive server

- It treats each `read()` as one request, and works in a quick test.
- Split request: it gives up after the first piece. Closing while data still arrives resets the connection, so even the 400 is lost.
- Two requests at once: the second one is silently dropped.

```sh
./server 8080 naive &
python3 raw.py 8080 split
python3 raw.py 8080 pipeline
kill %1
```

```output
> GET /hel
> lo HTTP/1.1\r\nHost: loc
> alhost\r\n\r\n
< 
* server closed the connection
```

```output
> GET /hello HTTP/1.1\r\nHost: localhost\r\n\r\nGET /files/note.txt HTTP/1.1\r\nHost: localhost\r\n\r\n
< HTTP/1.1 200 OK
< Date: Fri, 25 Dec 2026 22:36:18 GMT
< Content-Type: text/plain
< Content-Length: 6
< 
< hello\n
* connection still open
```

---

## A client that never finishes

One header line every half second, never the empty line. The server limits the time for a whole request (3 seconds here, checked once a second), not the time since the last byte.

```sh
./server 8080 3 &
python3 raw.py 8080 slow
kill %1
```

```output
one header line every 0.5 s: cut off after 5.0 s (BrokenPipeError)
```

---

## What keep-alive saves

- Measured on a small VPS over loopback; a real network adds at least one round trip per new connection.
- Keep the count small: each closed connection lingers, and this VPS's firewall tracks at most 5632 connections. A first try with 10000 requests hung.

```cpp bench.cpp
// bench.cpp: one blocking client, N requests, with and without keep-alive (net05).
#include "unique_fd.h"
#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>

static UniqueFd dial(int port) {
    UniqueFd s(socket(AF_INET, SOCK_STREAM | SOCK_CLOEXEC, 0));
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (connect(s.get(), (sockaddr*)&a, sizeof a) < 0) { perror("connect"); exit(1); }
    return s;
}

int main(int argc, char** argv) {
    int port = argc > 1 ? atoi(argv[1]) : 8080, n = argc > 2 ? atoi(argv[2]) : 2000;
    const std::string req = "GET /hello HTTP/1.1\r\nHost: localhost\r\n\r\n";
    for (bool keep : {true, false}) {
        auto t0 = std::chrono::steady_clock::now();
        UniqueFd s;
        for (int i = 0; i < n; i++) {
            if (!s) s = dial(port);
            if (send(s.get(), req.data(), req.size(), 0) != (ssize_t)req.size()) return 1;
            std::string got;
            char buf[1024];
            while (got.size() < 6 || got.compare(got.size() - 6, 6, "hello\n") != 0) {
                ssize_t r = read(s.get(), buf, sizeof buf);
                if (r <= 0) { puts("connection lost"); return 1; }
                got.append(buf, r);
            }
            if (!keep) s.reset();
        }
        double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        printf("%-27s %d requests, %6.1f us each\n",
               keep ? "one kept-alive connection:" : "a new connection each time:", n, sec / n * 1e6);
    }
}
```

```sh
./server 8080 10 &
./bench 8080 2000
kill %1
```

```output
one kept-alive connection:  2000 requests,  137.9 us each
a new connection each time: 2000 requests,  233.3 us each
```

---

## Cheat sheet

- One read is not one request: buffer, then parse.
- Head: ends at the first empty line (`\r\n\r\n`).
- Body: `Content-Length` bytes, or chunks until size 0, or nothing.
- Both length headers, or two different lengths: 400 and close.
- 400 malformed, 405 not allowed here (send `Allow`), 413 body too large, 431 headers too large, 501 unknown method.
- Limit the head, the body, and the time for one request.
- Decode a path once, then check it, then open it.

Next: **net10_io_uring_networking**, networking
