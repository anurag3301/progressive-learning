// cpp18 demo: one function, two implementations: one for the compiler, one for run time.
#include <cstdio>
#include <type_traits>

constexpr int popcount(unsigned x) {
    if (std::is_constant_evaluated()) {      // during constant evaluation
        int n = 0;
        for (; x; x &= x - 1) ++n;           // plain loop: always allowed
        return n;
    } else {
        return __builtin_popcount(x);        // run time: may become one instruction
    }
}

constexpr int wrong(unsigned x) {
    if constexpr (std::is_constant_evaluated())  // a mistake: always true here
        return 1;
    else
        return 0;
}

int main(int argc, char**) {
    constexpr int a = popcount(0xFF);
    int b = popcount(argc + 254);            // 255 when run with no arguments
    std::printf("%d %d %d\n", a, b, wrong(argc));
}
