// A unique_ptr to look at in gdb: what is really inside it?
#include <memory>

struct Del { void operator()(int* p) const noexcept { delete p; } };

int main() {
    std::unique_ptr<int> up(new int(42));
    std::unique_ptr<int, Del> ud(new int(7));
    std::unique_ptr<int, void (*)(int*)> uf(new int(9), [](int* p) { delete p; });
    return *up + *ud + *uf;     // breakpoint here
}
