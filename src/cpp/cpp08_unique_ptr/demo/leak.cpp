// The problem: a raw owning pointer leaks on every early exit.
// Build with -DFIXED to see the unique_ptr version.
#include <cstdio>
#include <memory>
#include <stdexcept>

struct Res {
    Res() { std::puts("  Res built"); }
    ~Res() { std::puts("  Res destroyed"); }
};

void may_throw(bool b) {
    if (b) throw std::runtime_error("boom");
}

#ifndef FIXED
void work(bool fail) {
    Res* r = new Res;
    may_throw(fail);        // throws: the delete below never runs
    delete r;
}
#else
void work(bool fail) {
    auto r = std::make_unique<Res>();
    may_throw(fail);        // throws: ~unique_ptr runs during unwinding
}
#endif

int main() {
    std::puts("work(false):");
    work(false);
    std::puts("work(true):");
    try {
        work(true);
    } catch (const std::exception& e) {
        std::printf("  caught: %s\n", e.what());
    }
}
