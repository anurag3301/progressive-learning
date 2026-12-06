// Three ways to write the overflow check without UB.
#include <climits>
#include <cstdio>

bool will_overflow_cmp(int x) { return x == INT_MAX; }      // compare first

bool will_overflow_builtin(int x) {                           // GCC/Clang builtin
    int r;
    return __builtin_add_overflow(x, 1, &r);
}

bool will_overflow_unsigned(int x) {                          // unsigned wraps, by definition
    return static_cast<unsigned>(x) + 1u > static_cast<unsigned>(INT_MAX);
}

int main() {
    std::printf("cmp=%d builtin=%d unsigned=%d\n", will_overflow_cmp(INT_MAX),
                will_overflow_builtin(INT_MAX), will_overflow_unsigned(INT_MAX));
    unsigned u = UINT_MAX;
    std::printf("UINT_MAX + 1 = %u\n", u + 1);
}
