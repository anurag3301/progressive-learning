// cpp18 demo: constexpr means "may be evaluated at compile time", not "is".
#include <cstdio>

constexpr int fib(int n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); }

int main() {
    int a = fib(25);                 // allowed at run time: a plain call at -O0
    constexpr int b = fib(25);       // required at compile time: a constant
    std::printf("%d %d\n", a, b);
}
