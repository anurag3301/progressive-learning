// bad_copy.cpp: an fd wrapper that forgot to delete its copy operations.
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>

struct NaiveFd {                       // destructor closes, copy is implicit
    int fd;
    ~NaiveFd() { std::printf("  ~NaiveFd closes fd %d\n", fd); ::close(fd); }
};

int main() {
    int log = -1;
    {
        NaiveFd a{::open("a.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644)};
        {
            NaiveFd b = a;             // compiles: copies the int
            std::printf("a.fd = %d, b.fd = %d\n", a.fd, b.fd);
        }                              // b closes fd 3
        log = ::open("log.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
        std::printf("log.txt opened as fd %d\n", log);
    }                                  // a closes fd 3 too: that is log.txt now
    if (::write(log, "hello\n", 6) < 0)
        std::printf("write(log) failed: %s\n", std::strerror(errno));
}
