// cpp15: reserve, resize, clear, shrink_to_fit, and the reserve-in-a-loop trap.
#include <chrono>
#include <cstdio>
#include <vector>

using Clock = std::chrono::steady_clock;

static double ms(Clock::time_point a, Clock::time_point b) {
    return std::chrono::duration<double, std::milli>(b - a).count();
}

int main() {
    std::vector<int> a, b;
    a.reserve(5);
    b.resize(5);
    std::printf("reserve(5): size=%zu capacity=%zu\n", a.size(), a.capacity());
    std::printf("resize(5):  size=%zu capacity=%zu  b[4]=%d\n", b.size(), b.capacity(), b[4]);

    std::vector<int> c(1000000, 1);
    c.clear();
    std::printf("after clear():         size=%zu capacity=%zu\n", c.size(), c.capacity());
    c.shrink_to_fit();
    std::printf("after shrink_to_fit(): size=%zu capacity=%zu\n", c.size(), c.capacity());

    // the trap: reserve(size() + 1) before each push_back
    const std::size_t n = 30000;
    for (int mode = 0; mode < 2; ++mode) {
        std::vector<int> v;
        std::size_t reallocs = 0;
        auto t0 = Clock::now();
        for (std::size_t i = 0; i < n; ++i) {
            std::size_t cap = v.capacity();
            if (mode == 1) v.reserve(v.size() + 1);   // exact: defeats geometric growth
            v.push_back(int(i));
            reallocs += v.capacity() != cap;
        }
        auto t1 = Clock::now();
        std::printf("%-26s %zu pushes: %5zu reallocations, %8.3f ms\n",
                    mode ? "reserve(size()+1) each:" : "plain push_back:", n, reallocs, ms(t0, t1));
    }
}
