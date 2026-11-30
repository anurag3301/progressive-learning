// make_logged.cpp: a factory that logs and then perfectly forwards its
// arguments to T's constructor, like std::make_unique does.
#include <memory>
#include <vector>
#include "tracer.h"

struct Order {
    Tracer customer;
    std::vector<int> items;
    Order(Tracer c, std::vector<int> i) : customer(std::move(c)), items(std::move(i)) {
        std::printf("  Order(%s, %zu items)\n", customer.name.c_str(), items.size());
    }
};

template <class T, class... Args>
std::unique_ptr<T> make_logged(Args&&... args) {
    std::printf("%s\n", __PRETTY_FUNCTION__);
    return std::unique_ptr<T>(new T(std::forward<Args>(args)...));
}

template <class T, class... Args>
std::unique_ptr<T> make_unforwarded(Args&&... args) {
    return std::unique_ptr<T>(new T(args...));    // the bug: args are lvalues here
}

int main() {
    Tracer ada("ada");
    std::vector<int> v = {3, 1};
    auto a = make_logged<Order>(ada, v);                                  // lvalues
    auto b = make_logged<Order>(Tracer("linus"), std::vector<int>{7, 7, 2, 9});  // rvalues
    auto t = make_logged<Tracer>("direct");                               // const char[7]
    std::puts("make_unforwarded<Order>(Tracer(\"grace\"), ...):");
    auto c = make_unforwarded<Order>(Tracer("grace"), std::vector<int>{5});
}
