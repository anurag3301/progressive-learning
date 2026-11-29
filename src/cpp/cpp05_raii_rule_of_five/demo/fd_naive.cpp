// Way 0: a destructor and nothing else. The compiler-generated copy copies the int.
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>

class Fd {
public:
    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}
    ~Fd() {
        if (::close(fd_) != 0)
            std::printf("close(%d) failed: %s\n", fd_, std::strerror(errno));
    }
    int get() const { return fd_; }
private:
    int fd_;
};

int main(int argc, char**) {
    int other = -1;
    {
        Fd a("/dev/null");
        {
            Fd b = a;                       // implicit copy: b.fd_ = a.fd_
            std::printf("a=%d b=%d\n", a.get(), b.get());
        }                                   // ~b closes fd 3
        if (argc > 1) {                     // "reuse" mode
            other = ::open("/etc/hostname", O_RDONLY);
            std::printf("other file got fd %d\n", other);
        }
    }                                       // ~a closes fd 3 again
    if (other >= 0) {
        char c;
        if (::read(other, &c, 1) < 0)
            std::printf("read(other) failed: %s\n", std::strerror(errno));
    }
}
