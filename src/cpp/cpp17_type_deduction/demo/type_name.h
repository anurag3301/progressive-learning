// type_name.h: the compiler's own spelling of a type, from __PRETTY_FUNCTION__.
// GCC prints "... [with T = const int&; std::string_view = ...]".
#pragma once
#include <string_view>

template <typename T>
constexpr std::string_view type_name() {
    std::string_view p = __PRETTY_FUNCTION__;
    auto b = p.find("T = ") + 4;
    auto e = p.find("; ", b);              // GCC: "; std::string_view = ..."
    if (e == std::string_view::npos) e = p.rfind(']');
    return p.substr(b, e - b);
}
