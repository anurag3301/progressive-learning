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
