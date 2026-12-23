// fdlib.cpp: the C++ code and the extern "C" layer around it.
#include "fdlib.hpp"
#include <cerrno>
#include <fcntl.h>
#include <new>
#include <system_error>
#include <unistd.h>

namespace fdlib {
void UniqueFd::reset(int fd) noexcept {
    if (fd_ >= 0) ::close(fd_);
    fd_ = fd;
}
UniqueFd open_read(const char* path) {
    int fd = ::open(path, O_RDONLY | O_CLOEXEC);
    if (fd < 0)
        throw std::system_error(errno, std::generic_category(), path);
    return UniqueFd(fd);
}
}  // namespace fdlib

struct fdlib_file {               // opaque to C and Rust
    fdlib::UniqueFd fd;
};

extern "C" fdlib_file* fdlib_open(const char* path) {
    try {                         // no exception may escape
        return new fdlib_file{fdlib::open_read(path)};
    } catch (const std::system_error& e) {
        errno = e.code().value();
        return nullptr;
    } catch (const std::bad_alloc&) {
        errno = ENOMEM;
        return nullptr;
    }
}
extern "C" ssize_t fdlib_read(fdlib_file* f, void* buf, size_t n) {
    return ::read(f->fd.get(), buf, n);
}
extern "C" int fdlib_fd(const fdlib_file* f) {
    return f->fd.get();
}
extern "C" void fdlib_close(fdlib_file* f) {
    delete f;                     // ~UniqueFd closes the fd
}
