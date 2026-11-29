// Way 1: the rule of three. Destructor, copy constructor, copy assignment.
#include <cstdio>
#include <fcntl.h>
#include <unistd.h>
#include <utility>

class Fd {
public:
    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}
    ~Fd() { if (fd_ >= 0) ::close(fd_); }
    Fd(const Fd& o) : fd_(o.fd_ >= 0 ? ::dup(o.fd_) : -1) {}   // deep copy
    Fd& operator=(Fd o) noexcept {      // copy-and-swap: o is already a copy
        std::swap(fd_, o.fd_);
        return *this;
    }                                   // ~o closes our old fd
    int get() const { return fd_; }
private:
    int fd_;
};

int main() {
    Fd a("/dev/null");
    Fd b = a;                  // copy ctor: dup
    Fd c("/etc/hostname");
    c = a;                     // copy assignment: dup, then close c's old fd
    std::printf("a=%d b=%d c=%d\n", a.get(), b.get(), c.get());
}
