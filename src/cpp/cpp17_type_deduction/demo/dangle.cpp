// dangle.cpp: decltype(auto) plus parentheses returns a reference to a local.
#include <cstdio>
#include <utility>
#include <vector>

decltype(auto) ok() {
    int value = 42;
    return value;          // decltype(value) = int: returned by value
}

decltype(auto) bad() {
    int value = 42;
    return (value);        // decltype((value)) = int&: a dangling reference
}

// the intended use: forward exactly what operator[] returns
template <typename C, typename I>
decltype(auto) at(C&& c, I i) { return std::forward<C>(c)[i]; }

int main() {
    std::setvbuf(stdout, nullptr, _IONBF, 0);   // print before a crash
    std::vector<int> v{1, 2, 3};
    at(v, 1) = 20;                              // int&: assignable
    std::printf("v[1]  = %d\n", v[1]);
    std::printf("ok()  = %d\n", ok());
    std::printf("bad() = %d\n", bad());
}
