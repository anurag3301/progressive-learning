// Way 2: the rule of five. Add move constructor and move assignment.
// Build with -DMOVE_NOEXCEPT= to see what a vector does when moves may throw.
#include <cstdio>
#include <fcntl.h>
#include <type_traits>
#include <unistd.h>
#include <utility>
#include <vector>

#ifndef MOVE_NOEXCEPT
#define MOVE_NOEXCEPT noexcept
#endif

class Fd {
public:
    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}
    ~Fd() { reset(); }
    Fd(const Fd& o) : fd_(o.fd_ >= 0 ? ::dup(o.fd_) : -1) {}
    Fd& operator=(const Fd& o) {
        Fd tmp(o);                          // copy-and-swap
        std::swap(fd_, tmp.fd_);
        return *this;
    }
    Fd(Fd&& o) MOVE_NOEXCEPT : fd_(std::exchange(o.fd_, -1)) {}
    Fd& operator=(Fd&& o) MOVE_NOEXCEPT {
        if (this != &o) { reset(); fd_ = std::exchange(o.fd_, -1); }
        return *this;
    }
    int get() const { return fd_; }
private:
    void reset() { if (fd_ >= 0) ::close(fd_); fd_ = -1; }
    int fd_;
};

int main() {
    std::printf("nothrow move: %d\n", std::is_nothrow_move_constructible_v<Fd>);
    Fd a("/dev/null");
    Fd b = std::move(a);                    // steals fd, a becomes -1
    std::printf("after move: a=%d b=%d\n", a.get(), b.get());

    std::vector<Fd> v;
    v.push_back(std::move(b));              // capacity 1
    v.emplace_back("/etc/hostname");        // grows: moves or copies the old element
    std::printf("v[0]=%d v[1]=%d\n", v[0].get(), v[1].get());
}
