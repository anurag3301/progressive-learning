// braced.cpp: auto deduces std::initializer_list from braces; a template does not.
#include <initializer_list>

template <typename T> void f(T param) {}
template <typename T> void g(std::initializer_list<T> param) {}

int main() {
    auto x = {1, 2, 3};   // OK: std::initializer_list<int>
    g({1, 2, 3});         // OK: T = int
    f({1, 2, 3});         // error: T cannot be deduced from a braced list
}
