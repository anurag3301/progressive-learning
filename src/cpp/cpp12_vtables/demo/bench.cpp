// cpp12: the cost of a virtual call depends mostly on the branch predictor.
// Sums area() over 1M shapes, 50 times. Same total work in every row.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <memory>
#include <random>
#include <vector>
#include "shapes.h"

// a non-virtual alternative: a tag and a switch
struct Tagged { enum Kind { C, S } kind; double v; };
__attribute__((noinline)) double tagged_area(const Tagged& t) {
    switch (t.kind) { case Tagged::C: return 3.14159 * t.v * t.v; default: return t.v * t.v; }
}

template <class F> void run(const char* label, F f) {
    auto t0 = std::chrono::steady_clock::now();
    double sum = 0;
    for (int rep = 0; rep < 50; ++rep) sum += f();
    auto ns = std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now() - t0).count();
    std::printf("%-30s %5.2f ns/call  (sum %.0f)\n", label, ns / (50.0 * (1 << 20)), sum);
}

int main() {
    const int N = 1 << 20;
    std::vector<std::unique_ptr<Shape>> owned;
    std::vector<Tagged> tags;
    std::mt19937 rng(42);
    for (int i = 0; i < N; ++i) {
        bool circle = rng() & 1;
        if (circle) owned.push_back(std::make_unique<Circle>(i, 1.0));
        else        owned.push_back(std::make_unique<Square>(i, 1.0));
        tags.push_back({circle ? Tagged::C : Tagged::S, 1.0});
    }
    std::vector<const Shape*> mixed, sorted;
    for (auto& p : owned) mixed.push_back(p.get());
    sorted = mixed;   // all circles first, then all squares: the target is predictable
    std::stable_partition(sorted.begin(), sorted.end(),
                          [](const Shape* s) { return dynamic_cast<const Circle*>(s) != nullptr; });
    std::vector<Tagged> tsorted = tags;
    std::stable_partition(tsorted.begin(), tsorted.end(), [](const Tagged& t) { return t.kind == Tagged::C; });

    run("virtual, types sorted", [&] { double s = 0; for (auto* p : sorted) s += p->area(); return s; });
    run("virtual, types mixed", [&] { double s = 0; for (auto* p : mixed) s += p->area(); return s; });
    run("switch,  types sorted", [&] { double s = 0; for (auto& t : tsorted) s += tagged_area(t); return s; });
    run("switch,  types mixed", [&] { double s = 0; for (auto& t : tags) s += tagged_area(t); return s; });
}
