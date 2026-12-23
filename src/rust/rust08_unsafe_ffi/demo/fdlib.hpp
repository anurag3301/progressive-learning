// fdlib.hpp: our C++ fd library, plus a C API for others.
#pragma once
#include <sys/types.h>

#ifdef __cplusplus
#include <utility>
namespace fdlib {
class UniqueFd {                  // move-only owner of one fd
public:
    explicit UniqueFd(int fd = -1) noexcept : fd_(fd) {}
    UniqueFd(UniqueFd&& o) noexcept
        : fd_(std::exchange(o.fd_, -1)) {}
    UniqueFd& operator=(UniqueFd&& o) noexcept {
        reset(std::exchange(o.fd_, -1));
        return *this;
    }
    UniqueFd(const UniqueFd&) = delete;
    UniqueFd& operator=(const UniqueFd&) = delete;
    ~UniqueFd() { reset(); }
    int get() const noexcept { return fd_; }
    void reset(int fd = -1) noexcept;
private:
    int fd_;
};
UniqueFd open_read(const char* path);  // throws system_error
}  // namespace fdlib
extern "C" {
#endif

// The C API: no classes, no exceptions. An opaque handle.
typedef struct fdlib_file fdlib_file;
fdlib_file* fdlib_open(const char* path);  // NULL + errno
ssize_t fdlib_read(fdlib_file* f, void* buf, size_t len);
int fdlib_fd(const fdlib_file* f);
void fdlib_close(fdlib_file* f);           // NULL is fine

#ifdef __cplusplus
}
#endif
