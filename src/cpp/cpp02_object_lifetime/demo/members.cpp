#include "tracer.h"

struct Base {
    Tracer t{"Base"};
};

struct Widget : Base {
    Tracer y{"member y"};   // declared first
    Tracer x{"member x"};
    // initializer list written in a different order: ignored for ordering
    Widget() : x("member x"), y("member y") { std::printf("  Widget body\n"); }
    ~Widget() { std::printf("  ~Widget body\n"); }
};

int main() {
    Widget w;
    std::printf("--- end of main\n");
}
