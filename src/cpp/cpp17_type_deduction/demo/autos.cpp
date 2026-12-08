// autos.cpp: auto, braces, decltype and decltype(auto), checked by the compiler.
#include <cstdio>
#include <initializer_list>
#include <type_traits>
#include <utility>
#include "type_name.h"

#define P(expr_type) std::printf("  %-26s %.*s\n", #expr_type, \
    (int)type_name<expr_type>().size(), type_name<expr_type>().data())

struct Point { int x; int y; };

int main() {
    int x = 27;
    const int cx = x;
    const int& rx = cx;
    std::printf("auto\n");
    auto a1 = rx;   P(decltype(a1));     // const and & dropped
    auto& a2 = rx;  P(decltype(a2));     // const kept
    auto&& a3 = x;  P(decltype(a3));     // lvalue: int&
    auto&& a4 = 27; P(decltype(a4));     // rvalue: int&&
    auto a5 = &cx;  P(decltype(a5));     // low-level const kept
    std::printf("braces\n");
    auto b1 = {27};     P(decltype(b1));
    auto b2{27};        P(decltype(b2));
    auto b3 = {1, 2};   P(decltype(b3));
    std::printf("decltype\n");
    P(decltype(x));
    P(decltype((x)));
    P(decltype(rx));
    P(decltype(x + 1));
    P(decltype(std::move(x)));
    Point pt{1, 2};
    const Point& cp = pt;
    P(decltype(cp.x));
    P(decltype((cp.x)));
    std::printf("decltype(auto)\n");
    decltype(auto) d1 = rx;    P(decltype(d1));
    decltype(auto) d2 = (x);   P(decltype(d2));
    decltype(auto) d3 = x + 1; P(decltype(d3));
    static_assert(std::is_same_v<decltype(a1), int>);
    static_assert(std::is_same_v<decltype(b1), std::initializer_list<int>>);
    static_assert(std::is_same_v<decltype((x)), int&>);
}
