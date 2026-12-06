// Over-aligned types: since C++17, new passes the alignment to operator new.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <new>

void* operator new(std::size_t n) {
    std::printf("  operator new(%zu)\n", n);
    if (void* p = std::malloc(n)) return p;
    throw std::bad_alloc{};
}
void* operator new(std::size_t n, std::align_val_t al) {
    std::printf("  operator new(%zu, align_val_t{%zu})\n", n, static_cast<std::size_t>(al));
    if (void* p = std::aligned_alloc(static_cast<std::size_t>(al), n)) return p;
    throw std::bad_alloc{};
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }
void operator delete(void* p, std::align_val_t) noexcept { std::free(p); }
void operator delete(void* p, std::size_t, std::align_val_t) noexcept { std::free(p); }

struct Plain { double d[8]; };
struct alignas(64) CacheLine { double d[8]; };

int main() {
    std::printf("__STDCPP_DEFAULT_NEW_ALIGNMENT__ = %zu\n",
                static_cast<std::size_t>(__STDCPP_DEFAULT_NEW_ALIGNMENT__));
    std::printf("alignof(Plain) = %zu, alignof(CacheLine) = %zu\n", alignof(Plain), alignof(CacheLine));

    std::puts("new Plain:");
    Plain* a = new Plain;
    std::puts("new CacheLine:");
    CacheLine* b = new CacheLine;
    std::printf("CacheLine address %% 64 = %zu\n", reinterpret_cast<std::uintptr_t>(b) % 64);
    delete a;
    delete b;
}
