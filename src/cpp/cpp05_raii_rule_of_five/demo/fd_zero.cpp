// Way 3: the rule of zero. unique_ptr with a custom deleter owns the fd;
// the class that uses it writes no special members at all.
#include <cstddef>
#include <cstdio>
#include <fcntl.h>
#include <memory>
#include <string>
#include <type_traits>
#include <unistd.h>
#include <utility>

struct FdCloser {
    struct pointer {                        // unique_ptr stores this instead of int*
        int fd = -1;
        pointer(std::nullptr_t = nullptr) {}
        pointer(int f) : fd(f) {}
        explicit operator bool() const { return fd >= 0; }
        friend bool operator==(pointer, pointer) = default;
    };
    void operator()(pointer p) const noexcept { ::close(p.fd); }
};
using UniqueFd = std::unique_ptr<int, FdCloser>;

struct Logger {                             // rule of zero: nothing declared
    UniqueFd fd;
    std::string name;
};

int main() {
    static_assert(!std::is_copy_constructible_v<Logger>);
    static_assert(std::is_nothrow_move_constructible_v<Logger>);
    Logger a{UniqueFd(::open("/dev/null", O_RDONLY)), "null-log"};
    Logger b = std::move(a);
    std::printf("a.fd=%d b.fd=%d\n", a.fd.get().fd, b.fd.get().fd);
    std::printf("sizeof(UniqueFd)=%zu sizeof(int)=%zu\n", sizeof(UniqueFd), sizeof(int));
#ifdef TRY_COPY
    Logger c = b;
#endif
}
