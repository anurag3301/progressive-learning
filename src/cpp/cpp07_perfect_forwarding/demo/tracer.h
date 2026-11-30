// tracer.h: a type that prints every construction, copy and move.
#pragma once
#include <cstdio>
#include <string>
#include <utility>

struct Tracer {
    std::string name;
    Tracer(const char* n) : name(n) { std::printf("  ctor(%s)\n", n); }
    Tracer(const Tracer& o) : name(o.name) { std::printf("  copy(%s)\n", name.c_str()); }
    Tracer(Tracer&& o) noexcept : name(std::move(o.name)) { std::printf("  move(%s)\n", name.c_str()); }
};
