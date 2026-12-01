// unique_ptr and class hierarchies: virtual destructor, converting move, arrays.
#include <cstdio>
#include <memory>

struct Base {
#ifdef VIRTUAL
    virtual
#endif
    ~Base() { std::puts("  ~Base"); }
};
struct Derived : Base {
    ~Derived() { std::puts("  ~Derived"); }
};

int main() {
    std::puts("unique_ptr<Base> holding a Derived:");
    {
        std::unique_ptr<Derived> d = std::make_unique<Derived>();
        std::unique_ptr<Base> b = std::move(d);      // converting move constructor
        std::printf("  d is %s, b is %s\n", d ? "set" : "null", b ? "set" : "null");
    }
    std::puts("array form:");
    {
        auto arr = std::make_unique<int[]>(4);       // value-initialised: all zero
        arr[2] = 7;
        std::printf("  arr[0]=%d arr[2]=%d\n", arr[0], arr[2]);
    }
}
