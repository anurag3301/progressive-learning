// cpp18 demo: if constexpr discards the branch that does not apply.
#include <cstdio>
#include <string>
#include <type_traits>

template <typename T>
std::size_t length(const T& x) {
#ifdef PLAIN
    if (std::is_integral_v<T>)               // a normal if: both branches compiled
#else
    if constexpr (std::is_integral_v<T>)     // the false branch is discarded
#endif
        return std::to_string(x).size();
    else
        return x.size();
}

int main() {
    std::printf("%zu %zu\n", length(12345), length(std::string("hello")));
}
