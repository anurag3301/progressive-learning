// basic.cpp: UniqueFd in action (move, release, reset, self-move, sizeof).
#include "unique_fd.h"
#include <cstdio>
#include <type_traits>
#include <vector>

static_assert(!std::is_copy_constructible_v<UniqueFd>);
static_assert(std::is_nothrow_move_constructible_v<UniqueFd>);
static_assert(std::is_nothrow_move_assignable_v<UniqueFd>);
static_assert(sizeof(UniqueFd) == sizeof(int));

int main() {
    UniqueFd a = open_fd("a.txt", O_WRONLY | O_CREAT | O_TRUNC);
    std::printf("a=%d\n", a.get());
    UniqueFd b = std::move(a);                  // ownership moves, no syscall
    std::printf("after move: a=%d b=%d\n", a.get(), b.get());

    b = std::move(b);                           // self-move: must not close
    std::printf("after self-move: b=%d\n", b.get());

    b.reset(::open("b.txt", O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644));
    std::printf("after reset: b=%d\n", b.get());   // old fd closed first? see strace

    int raw = b.release();                      // we own raw now
    std::printf("after release: b=%d raw=%d\n", b.get(), raw);
    ::close(raw);

    std::vector<UniqueFd> v;
    for (int i = 0; i < 3; ++i)
        v.push_back(open_fd("a.txt", O_RDONLY));   // moves only, never copies
    std::printf("vector holds fds %d %d %d\n", v[0].get(), v[1].get(), v[2].get());
    std::printf("sizeof(UniqueFd) = %zu\n", sizeof(UniqueFd));
    std::printf("end of main\n");
}                                               // v's three fds closed here
