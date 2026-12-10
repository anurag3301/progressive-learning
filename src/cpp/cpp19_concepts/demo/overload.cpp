// cpp19: overloading on constraints. The more constrained overload wins when
// its constraints subsume the other's. Plus a requires expression.
#include <cstdio>
#include <list>
#include <string>
#include <vector>

#include "checksum.hpp"

template <ByteRange R>
const char* which(const R&) { return "ByteRange: one element at a time"; }

template <ByteRange R>
    requires std::ranges::contiguous_range<R>
const char* which(const R&) { return "ByteRange && contiguous: data() and size()"; }

// a requires expression: a compile-time "does this code compile?" check
template <class T>
concept Sized = requires(const T& t) {
    t.size();                                       // simple requirement
    { t.size() } -> std::convertible_to<std::size_t>; // compound requirement
    typename T::value_type;                         // type requirement
};

template <class T>
void describe(const T& t) {
    if constexpr (requires { t.data(); })
        std::printf("  has data(): contiguous storage\n");
    else
        std::printf("  no data()\n");
}

int main() {
    std::string s = "Wikipedia";
    std::list<char> l(s.begin(), s.end());
    std::vector<unsigned char> v(s.begin(), s.end());
    std::printf("string        -> %s\n", which(s));
    std::printf("vector<uchar> -> %s\n", which(v));
    std::printf("list<char>    -> %s\n", which(l));
    std::printf("Sized<std::list<char>> %d, Sized<int> %d\n", Sized<std::list<char>>, Sized<int>);
    std::printf("describe(string):\n");
    describe(s);
    std::printf("describe(list<char>):\n");
    describe(l);
}
