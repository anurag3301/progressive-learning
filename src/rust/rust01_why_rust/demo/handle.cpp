// rust01: an RAII file handle in C++ (move-only, like cpp05/cpp06).
#include <fcntl.h>
#include <unistd.h>
#include <cstdio>
#include <cstring>
#include <utility>

class FileHandle {
    int fd_ = -1;
    const char* name_;
public:
    FileHandle(const char* path, const char* name)
        : fd_(::open(path, O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644)), name_(name) {
        std::printf("open  %s -> fd %d\n", name_, fd_);
    }
    FileHandle(FileHandle&& o) noexcept : fd_(std::exchange(o.fd_, -1)), name_(o.name_) {}
    FileHandle(const FileHandle&) = delete;
    FileHandle& operator=(const FileHandle&) = delete;
    ~FileHandle() {
        std::printf("close %s (fd %d)\n", name_, fd_);
        if (fd_ != -1) ::close(fd_);
    }
    void write(const char* s) {
        ssize_t n = ::write(fd_, s, std::strlen(s));
        std::printf("write %s: %zd%s\n", name_, n, n < 0 ? " (failed)" : "");
    }
};

void consume(FileHandle h) { h.write("consumed\n"); }

int main() {
    FileHandle a("/tmp/rust01_a.txt", "a");
    a.write("hello\n");
    FileHandle b = std::move(a);
    a.write("oops\n");              // use after move: compiles, fails at run time
    consume(std::move(b));
    std::puts("end of main");
}
