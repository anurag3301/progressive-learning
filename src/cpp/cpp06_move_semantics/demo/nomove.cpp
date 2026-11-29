// std::move is only a cast to an rvalue reference. It moves nothing by itself.
#include <cstdio>
#include <string>
#include <type_traits>
#include <utility>

int main() {
    std::string s = "a string that lives on the heap!";
    static_assert(std::is_same_v<decltype(std::move(s)), std::string&&>);

    std::move(s);                                  // a cast, result discarded
    std::printf("after std::move(s);      s.size() = %zu\n", s.size());

    std::string&& r = std::move(s);                // binds a reference, still no move
    std::printf("after string&& r = ...;  s.size() = %zu\n", s.size());

    std::string t = std::move(s);                  // the move constructor does the work
    std::printf("after string t = ...;    s.size() = %zu, t.size() = %zu\n", s.size(), t.size());

    const std::string cs = "a const string can never be moved from";
    std::string u = std::move(cs);                 // const string&& -> picks the copy ctor
    std::printf("const source:            cs.size() = %zu, u.size() = %zu\n", cs.size(), u.size());
    (void)r;
}
