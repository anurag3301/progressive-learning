// cpp20: a type-safe log(fmt, args...). The number of {} holes is checked at
// compile time, and every argument must be printable with operator<<.
#pragma once
#include <cstddef>
#include <iostream>
#include <string_view>
#include <type_traits>

namespace tl {

consteval std::size_t count_holes(std::string_view s) {
    std::size_t n = 0;
    for (std::size_t i = 0; i + 1 < s.size(); ++i)
        if (s[i] == '{' && s[i + 1] == '}') { ++n; ++i; }
    return n;
}

template <class... Ts>
struct fmt {
    std::string_view s;
    consteval fmt(const char* str) : s(str) {
        if (count_holes(s) != sizeof...(Ts))
            throw "log: number of {} does not match number of arguments";
    }
};

template <class T>
concept Printable = requires(std::ostream& os, const T& v) { os << v; };

template <Printable... Ts>
void log(fmt<std::type_identity_t<Ts>...> f, const Ts&... args) {
    std::size_t pos = 0;
    [[maybe_unused]] auto one = [&](const auto& a) {   // text up to the next {}, then a
        std::size_t hole = f.s.find("{}", pos);
        std::cout << f.s.substr(pos, hole - pos) << a;
        pos = hole + 2;
    };
    (one(args), ...);                            // fold over the comma operator
    std::cout << f.s.substr(pos) << '\n';
}

}  // namespace tl
