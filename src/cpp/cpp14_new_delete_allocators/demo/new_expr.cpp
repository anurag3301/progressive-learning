// A new expression = operator new (raw memory) + the constructor.
// If the constructor throws, the memory is given back automatically.
#include <cstdio>
#include <cstdlib>
#include <new>
#include <stdexcept>

struct Widget {
    int id;
    explicit Widget(int i) : id(i) {
        std::printf("  Widget(%d) at %p\n", i, static_cast<void*>(this));
        if (i < 0) throw std::invalid_argument("negative id");
    }
    ~Widget() { std::printf("  ~Widget(%d)\n", id); }

    // class-specific allocation functions, only to watch them being called
    static void* operator new(std::size_t n) {
        void* p = std::malloc(n);
        std::printf("  Widget::operator new(%zu) -> %p\n", n, p);
        if (!p) throw std::bad_alloc{};
        return p;
    }
    static void operator delete(void* p) noexcept {
        std::printf("  Widget::operator delete(%p)\n", p);
        std::free(p);
    }
};

int main() {
    std::puts("new Widget(1):");
    Widget* w = new Widget(1);
    std::puts("delete w:");
    delete w;

    std::puts("new Widget(-1):");
    try {
        Widget* bad = new Widget(-1);
        delete bad;
    } catch (const std::exception& e) {
        std::printf("  caught: %s\n", e.what());
    }
}
