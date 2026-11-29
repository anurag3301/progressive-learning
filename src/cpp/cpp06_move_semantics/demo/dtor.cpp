// A user-declared destructor silently removes the implicit move constructor.
#include <cstdio>
#include <vector>

struct Member {
    static inline long copies = 0, moves = 0;
    Member() = default;
    Member(const Member&) { ++copies; }
    Member(Member&&) noexcept { ++moves; }
};

struct Plain    { Member m; };                    // rule of zero: gets a move ctor
struct WithDtor { Member m; ~WithDtor() {} };     // no implicit move: copies instead

template <class T>
void run(const char* name) {
    Member::copies = Member::moves = 0;
    std::vector<T> v;
    for (int i = 0; i < 1000; ++i) v.emplace_back();
    std::printf("%-9s 1000 emplace_backs: %ld copies, %ld moves\n", name, Member::copies, Member::moves);
}

int main() {
    run<Plain>("Plain");
    run<WithDtor>("WithDtor");
}
