// Count copies and moves while a std::vector grows, with and without noexcept.
#include <cstdio>
#include <type_traits>
#include <vector>

struct Stats { long copies = 0, moves = 0; };

template <bool NoExcept>
struct Counted {
    static inline Stats st;
    int v;
    Counted(int x) : v(x) {}
    Counted(const Counted& o) : v(o.v) { ++st.copies; }
    Counted(Counted&& o) noexcept(NoExcept) : v(o.v) { ++st.moves; }
};

template <bool NoExcept>
void grow(const char* name, int n, bool verbose) {
    using C = Counted<NoExcept>;
    std::printf("%s  (is_nothrow_move_constructible = %d)\n", name,
                (int)std::is_nothrow_move_constructible_v<C>);
    std::vector<C> v;
    for (int i = 0; i < n; ++i) {
        auto cap = v.capacity();
        Stats before = C::st;
        v.push_back(C(i));          // the new element itself is moved in
        if (verbose && v.capacity() != cap)
            std::printf("  push %2d: capacity %2zu -> %2zu, old elements: %ld copied, %ld moved\n",
                        i + 1, cap, v.capacity(), C::st.copies - before.copies,
                        C::st.moves - before.moves - 1);
    }
    std::printf("  total for %d push_backs: %ld copies, %ld moves\n", n, C::st.copies, C::st.moves);
    C::st = {};
}

int main(int argc, char**) {
    int n = argc > 1 ? 1000000 : 17;
    bool verbose = argc == 1;
    grow<true>("move ctor noexcept", n, verbose);
    grow<false>("move ctor may throw", n, verbose);
}
