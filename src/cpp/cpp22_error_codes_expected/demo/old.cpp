// cpp22: the old wrapper. A constructor can't return anything, so a failure stays silent.
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>

class Fd {
public:
    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}
    ~Fd() { if (fd_ >= 0) ::close(fd_); }
    Fd(const Fd&) = delete;
    Fd& operator=(const Fd&) = delete;
    int get() const { return fd_; }
private:
    int fd_;                       // -1 means: it didn't work
};

int main() {
    Fd f("setings.txt");           // a typo: this file doesn't exist
    std::puts("file opened, let's read");

    char buf[64];
    if (::read(f.get(), buf, sizeof buf) < 0)
        std::printf("read: %s\n", std::strerror(errno));
}
