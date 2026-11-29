// Only const T& and T&&: the classic copy/move pair.
#include <cstdio>
#include <utility>

struct Widget { int id = 0; };

void g(const Widget&) { std::puts("  -> g(const Widget&)  (copy)"); }
void g(Widget&&)      { std::puts("  -> g(Widget&&)       (move)"); }

int main() {
    Widget w;
    std::puts("g(w)");            g(w);
    std::puts("g(Widget{})");     g(Widget{});
    std::puts("g(std::move(w))"); g(std::move(w));
}
