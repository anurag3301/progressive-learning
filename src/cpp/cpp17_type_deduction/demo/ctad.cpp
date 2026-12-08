// ctad.cpp: class template argument deduction (C++17), and auto with a proxy.
#include <cstdio>
#include <mutex>
#include <string_view>
#include <utility>
#include <vector>
#include "type_name.h"

#define P(x) std::printf("  %-6s %.*s\n", #x, (int)type_name<decltype(x)>().size(), type_name<decltype(x)>().data())

template <typename T>
struct Wrapper {
    T value;
};
Wrapper(const char*) -> Wrapper<std::string_view>;   // a user-written deduction guide

std::vector<bool> flags() { return {true, false, true}; }

int main() {
    std::vector v{1, 2, 3};
    std::vector w{v};               // a copy: vector<int>, not vector<vector<int>>
    std::vector ww{v, v};           // two elements: vector<vector<int>>
    std::pair p{1, 2.5};
    Wrapper s{"text"};
    std::mutex m;
    std::lock_guard lock{m};
    P(v); P(w); P(ww); P(p); P(s); P(lock);

    auto b = flags()[0];            // not bool!
    bool c = flags()[0];
    std::printf("auto b = flags()[0];  b is %.*s\n", (int)type_name<decltype(b)>().size(), type_name<decltype(b)>().data());
    std::printf("bool c = flags()[0];  c = %d\n", c);
}
