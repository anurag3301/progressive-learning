// leak.cpp: an exception between open() and close() leaks a raw fd.
#include "unique_fd.h"
#include <cstdio>
#include <stdexcept>
#include <string>

static int open_fds() {                         // count valid fds, opening none
    int n = 0;
    for (int fd = 0; fd < 4096; ++fd) n += ::fcntl(fd, F_GETFD) != -1;
    return n;
}

static void parse(int fd) {                     // pretend the content is bad
    char c;
    if (::read(fd, &c, 1) >= 0) throw std::runtime_error("bad header");
}

static void load_raw(const char* path) {
    int fd = ::open(path, O_RDONLY | O_CLOEXEC);
    if (fd < 0) throw std::system_error(errno, std::generic_category(), path);
    parse(fd);                                  // throws: close() never runs
    ::close(fd);
}

static void load_owned(const char* path) {
    UniqueFd fd = open_fd(path, O_RDONLY);
    parse(fd.get());                            // throws: ~UniqueFd closes
}

int main() {
    std::printf("open fds at start: %d\n", open_fds());
    std::string last;
    for (int i = 0; i < 1000; ++i)
        try { load_raw("a.txt"); } catch (const std::exception& e) { last = e.what(); }
    std::printf("after 1000 failed load_raw:   %d  (last error: %s)\n", open_fds(), last.c_str());
    for (int i = 0; i < 1000; ++i)
        try { load_owned("a.txt"); } catch (const std::exception&) {}
    std::printf("after 1000 failed load_owned: %d\n", open_fds());
    try { load_owned("missing.txt"); }
    catch (const std::system_error& e) {
        std::printf("open_fd threw: %s (errno %d)\n", e.what(), e.code().value());
    }
}
