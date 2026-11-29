#pragma once
#include <cstdio>

// Logs every constructor and destructor call with the object's name.
struct Tracer {
    const char* name;
    explicit Tracer(const char* n) : name(n) { std::printf("  ctor %s\n", name); }
    ~Tracer() { std::printf("  dtor %s\n", name); }
};
