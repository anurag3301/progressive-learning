// C++17: a prvalue is not an object yet, so no copy or move is needed.
#include <cstdio>

struct Pinned {
    Pinned()              { std::puts("Pinned()"); }
    Pinned(const Pinned&) = delete;
    Pinned(Pinned&&)      = delete;
    ~Pinned()             { std::puts("~Pinned()"); }
    int v = 7;
};

Pinned make() { return Pinned{}; }

int main() {
    Pinned p = make();
    Pinned q = Pinned(Pinned(Pinned()));
    std::printf("p.v = %d\n", p.v);
    const Pinned& r = Pinned{};   // temporary materialized, lifetime extended
    std::printf("r.v = %d, then main ends\n", r.v);
}
