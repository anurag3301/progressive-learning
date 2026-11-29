// Which overload does each expression pick?
#include <cstdio>
#include <utility>

struct Widget { int id = 0; };

void f(Widget&)       { std::puts("  -> f(Widget&)"); }
void f(const Widget&) { std::puts("  -> f(const Widget&)"); }
void f(Widget&&)      { std::puts("  -> f(Widget&&)"); }

Widget make() { return Widget{}; }

void sink(Widget&& w) {
    std::puts("inside sink: f(w)");
    f(w);                 // w has a name: it is an lvalue
    std::puts("inside sink: f(std::move(w))");
    f(std::move(w));
}

int main() {
    Widget w;
    const Widget cw;
    std::puts("f(w)");             f(w);
    std::puts("f(cw)");            f(cw);
    std::puts("f(Widget{})");      f(Widget{});
    std::puts("f(make())");        f(make());
    std::puts("f(std::move(w))");  f(std::move(w));
    std::puts("f(std::move(cw))"); f(std::move(cw));
    sink(Widget{});
}
