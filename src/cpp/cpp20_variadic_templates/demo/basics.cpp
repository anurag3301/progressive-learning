// cpp20: what a parameter pack is, and what the compiler deduces for it.
#include <cstdio>
#include <string>

template <class... Ts>              // Ts: a template parameter pack (types)
void show(Ts&&... args) {           // args: a function parameter pack (values)
    std::printf("%zu args: %s\n", sizeof...(args), __PRETTY_FUNCTION__);
}

int main() {
    int n = 7;
    const std::string s = "hi";
    show();
    show(42);
    show(n, 3.5, "abc");
    show(s, 'x', nullptr);
}
