// What a deep copy costs compared with a move: a vector of one million strings.
#include <chrono>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

using Clock = std::chrono::steady_clock;

static double ms(Clock::time_point a, Clock::time_point b) {
    return std::chrono::duration<double, std::milli>(b - a).count();
}

int main() {
    std::vector<std::string> src;
    for (int i = 0; i < 1000000; ++i)
        src.push_back("a string long enough to need the heap #" + std::to_string(i));

    auto t0 = Clock::now();
    std::vector<std::string> copy = src;              // 1M allocations + memcpy
    auto t1 = Clock::now();
    std::vector<std::string> moved = std::move(src);  // swaps three pointers
    auto t2 = Clock::now();

    std::printf("copy: %8.3f ms  (%zu strings)\n", ms(t0, t1), copy.size());
    std::printf("move: %8.3f ms  (%zu strings, source now %zu)\n", ms(t1, t2), moved.size(), src.size());
}
