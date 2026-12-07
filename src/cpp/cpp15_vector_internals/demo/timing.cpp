// cpp15: filling a vector of 10 million ints three ways. Timings vary per run.
#include <chrono>
#include <cstdio>
#include <vector>

using Clock = std::chrono::steady_clock;

int main() {
    const int n = 10'000'000;
    long sink = 0;
    for (int mode = 0; mode < 3; ++mode) {
        auto t0 = Clock::now();
        std::vector<int> v;
        if (mode == 0) {
            for (int i = 0; i < n; ++i) v.push_back(i);
        } else if (mode == 1) {
            v.reserve(n);
            for (int i = 0; i < n; ++i) v.push_back(i);
        } else {
            v.resize(n);
            for (int i = 0; i < n; ++i) v[i] = i;
        }
        auto t1 = Clock::now();
        sink += v[n / 2];
        static const char* name[] = {"push_back, no reserve", "reserve(n) + push_back", "resize(n) + v[i] = i"};
        std::printf("%-24s %7.2f ms\n", name[mode],
                    std::chrono::duration<double, std::milli>(t1 - t0).count());
    }
    return sink == 0;
}
