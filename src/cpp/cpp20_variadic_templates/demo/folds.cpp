// cpp20: C++17 fold expressions.
#include <iostream>
#include <type_traits>

template <class... Ts> auto sum(Ts... xs)   { return (xs + ...); }        // unary right fold
template <class... Ts> auto sum0(Ts... xs)  { return (0 + ... + xs); }    // binary left fold
template <class... Ts> auto rsub(Ts... xs)  { return (xs - ...); }        // x1 - (x2 - x3)
template <class... Ts> auto lsub(Ts... xs)  { return (... - xs); }        // (x1 - x2) - x3
template <class... Ts> bool all(Ts... bs)   { return (bs && ...); }       // empty: true
template <class... Ts> bool any(Ts... bs)   { return (bs || ...); }       // empty: false

template <class T, class... Us>
constexpr bool all_same = (std::is_same_v<T, Us> && ...);

template <class... Ts>
void print_all(const Ts&... xs) {
    ((std::cout << xs << ' '), ...);                                       // comma fold
    std::cout << '\n';
}

template <class... Ts>
void print_sep(const Ts&... xs) {
    int i = 0;
    ((std::cout << (i++ ? ", " : "") << xs), ...);
    std::cout << '\n';
}

int main() {
    std::cout << "sum(1, 2, 3, 4)  = " << sum(1, 2, 3, 4) << '\n';
    std::cout << "sum(1, 2.5)      = " << sum(1, 2.5) << '\n';
    std::cout << "sum0()           = " << sum0() << '\n';
    std::cout << "rsub(1, 2, 3)    = " << rsub(1, 2, 3) << "   // 1 - (2 - 3)\n";
    std::cout << "lsub(1, 2, 3)    = " << lsub(1, 2, 3) << "  // (1 - 2) - 3\n";
    std::cout << "all() = " << all() << ", any() = " << any() << '\n';
    std::cout << "all_same<int, int, int>  = " << all_same<int, int, int> << '\n';
    std::cout << "all_same<int, int, long> = " << all_same<int, int, long> << '\n';
    print_all(1, "two", 3.0, 'c');
    print_sep(1, "two", 3.0, 'c');
}
