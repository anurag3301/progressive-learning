// cpp21: what does an error cost, as a return value and as an exception?
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <vector>

struct Oops { int code; };
volatile int sink;

[[gnu::noipa]] int by_code(int depth, bool fail) {      // -1 means "failed"
    if (depth == 0) return fail ? -1 : 1;
    int r = by_code(depth - 1, fail);
    if (r < 0) return r;
    return r + 1;
}

[[gnu::noipa]] int by_throw(int depth, bool fail) {
    if (depth == 0) {
        if (fail) throw Oops{1};
        return 1;
    }
    return by_throw(depth - 1, fail) + 1;
}

template <class F>
double ns_per_call(int calls, F f) {                    // median of 9 rounds
    std::vector<double> t;
    for (int round = 0; round < 9; ++round) {
        auto a = std::chrono::steady_clock::now();
        for (int i = 0; i < calls; ++i) f();
        auto b = std::chrono::steady_clock::now();
        t.push_back(std::chrono::duration<double, std::nano>(b - a).count() / calls);
    }
    std::sort(t.begin(), t.end());
    return t[t.size() / 2];
}

int main() {
    for (int depth : {1, 10}) {
        auto code = [&](bool fail) { sink = by_code(depth, fail); };
        auto thrw = [&](bool fail) {
            try { sink = by_throw(depth, fail); } catch (const Oops& e) { sink = e.code; }
        };
        std::printf("%2d calls deep, all fine:  return code %7.1f ns   exception %7.1f ns\n", depth,
                    ns_per_call(1000000, [&] { code(false); }), ns_per_call(1000000, [&] { thrw(false); }));
        std::printf("%2d calls deep, it fails:  return code %7.1f ns   exception %7.1f ns\n", depth,
                    ns_per_call(1000000, [&] { code(true); }), ns_per_call(50000, [&] { thrw(true); }));
    }
}
