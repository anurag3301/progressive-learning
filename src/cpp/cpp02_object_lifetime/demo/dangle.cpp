#include "tracer.h"

Tracer make(const char* n) { return Tracer(n); }
const Tracer& pass(const Tracer& t) { return t; }

const Tracer& bad() {
    Tracer t("local");
    return t;          // reference to a dead object
}

int main() {
    std::printf("A: extension does not pass through a function\n");
    const Tracer& r = pass(make("temp"));
    std::printf("A: r is now dangling\n");
    (void)r;
}
