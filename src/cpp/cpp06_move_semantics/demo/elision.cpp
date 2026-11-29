// Copy elision (RVO / NRVO) versus moves when returning from a function.
#include <cstdio>
#include <utility>

struct Tracer {
    Tracer() { std::puts("    default ctor"); }
    Tracer(const Tracer&) { std::puts("    copy ctor"); }
    Tracer(Tracer&&) noexcept { std::puts("    move ctor"); }
    ~Tracer() {}
};

Tracer make_prvalue() { return Tracer(); }            // RVO: guaranteed since C++17
Tracer make_named() { Tracer t; return t; }           // NRVO: allowed, GCC does it
Tracer make_moved() { Tracer t; return std::move(t); } // blocks NRVO: forces a move
Tracer make_two(bool b) {                              // two candidates: no NRVO,
    Tracer x, y;                                       // but the return is an
    if (b) return x;                                   // implicit move
    return y;
}
Tracer make_cond(bool b) {                             // ?: is not a plain name:
    Tracer x, y;                                       // no implicit move, a copy
    return b ? x : y;
}

int main() {
    std::puts("make_prvalue:"); Tracer a = make_prvalue();
    std::puts("make_named:");   Tracer b = make_named();
    std::puts("make_moved:");   Tracer c = make_moved();
    std::puts("make_two:");     Tracer d = make_two(true);
    std::puts("make_cond:");    Tracer e = make_cond(true);
}
