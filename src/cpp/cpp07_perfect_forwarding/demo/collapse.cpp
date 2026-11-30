// collapse.cpp: what T becomes for a forwarding reference T&&, and the
// four reference-collapsing rules.
#include <cstdio>
#include <type_traits>
#include <utility>

template <class T>
void show(T&&) { std::puts(__PRETTY_FUNCTION__); }

int main() {
    int a = 1;
    const int c = 2;
    show(a);              // lvalue int
    show(c);              // lvalue const int
    show(3);              // prvalue
    show(std::move(a));   // xvalue

    using L = int&;
    using R = int&&;
    static_assert(std::is_same_v<L&,  int&>);    // &  &  -> &
    static_assert(std::is_same_v<L&&, int&>);    // &  && -> &
    static_assert(std::is_same_v<R&,  int&>);    // && &  -> &
    static_assert(std::is_same_v<R&&, int&&>);   // && && -> &&
    std::puts("all four collapsing rules hold");
}
