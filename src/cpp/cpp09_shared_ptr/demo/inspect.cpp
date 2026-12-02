// cpp09: look inside a shared_ptr and its control block with gdb.
#include <memory>

struct Widget {
    int id = 7;
};

int main() {
    auto a = std::make_shared<Widget>();
    auto b = a;
    std::weak_ptr<Widget> w = a;
    return b->id + (w.expired() ? 1 : 0);   // break here (line 12)
}
