#include "tracer.h"

Tracer make(const char* n) { return Tracer(n); }

int main() {
    std::printf("1: plain temporary\n");
    make("temp");
    std::printf("1: next statement\n");

    std::printf("2: bound to const&\n");
    const Tracer& r = make("extended");
    std::printf("2: still alive: %s\n", r.name);

    std::printf("3: end of main\n");
}
