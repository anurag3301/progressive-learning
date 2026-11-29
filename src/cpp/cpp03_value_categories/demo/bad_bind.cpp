// A non-const lvalue reference cannot bind to an rvalue.
struct Widget { int id = 0; };

void h(Widget&) {}

int main() {
    h(Widget{});
}
