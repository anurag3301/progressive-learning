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
