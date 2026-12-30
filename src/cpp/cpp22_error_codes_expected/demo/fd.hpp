// cpp22: the new wrapper. open() hands back a file, or the reason why there is none.
#pragma once
#include <cerrno>
#include <expected>
#include <fcntl.h>
#include <string>
#include <system_error>
#include <unistd.h>
#include <utility>

inline std::error_code last_error() { return {errno, std::system_category()}; }

class Fd {
public:
    [[nodiscard]] static std::expected<Fd, std::error_code> open(const char* path) {
        int fd = ::open(path, O_RDONLY);
        if (fd < 0)
            return std::unexpected(last_error());
        return Fd(fd);
    }

    [[nodiscard]] std::expected<std::string, std::error_code> read_some() const {
        std::string s(64, '\0');
        ssize_t n = ::read(fd_, s.data(), s.size());
        if (n < 0)
            return std::unexpected(last_error());
        s.resize(static_cast<std::size_t>(n));
        return s;
    }

    Fd(Fd&& o) noexcept : fd_(std::exchange(o.fd_, -1)) {}
    Fd& operator=(Fd&& o) noexcept { std::swap(fd_, o.fd_); return *this; }
    ~Fd() { if (fd_ >= 0) ::close(fd_); }

private:
    explicit Fd(int fd) : fd_(fd) {}     // private: only open() can make one
    int fd_;
};
