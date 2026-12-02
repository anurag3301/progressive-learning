// cpp09: count heap allocations by replacing the global operator new/delete.
// shared_ptr<T>(new T) allocates twice; make_shared allocates once.
// With make_shared, a weak_ptr keeps the whole block (object storage too) alive.
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <new>

static bool tracing = false;

void* operator new(std::size_t n) {
    void* p = std::malloc(n);
    if (!p) throw std::bad_alloc();
    if (tracing) std::printf("    operator new(%zu) -> %p\n", n, p);
    return p;
}
void operator delete(void* p) noexcept {
    if (tracing) std::printf("    operator delete(%p)\n", p);
    std::free(p);
}
void operator delete(void* p, std::size_t n) noexcept {
    if (tracing) std::printf("    operator delete(%p, %zu)\n", p, n);
    std::free(p);
}

struct Big {
    char data[1000];
    Big() { std::printf("    Big()\n"); }
    ~Big() { std::printf("    ~Big()\n"); }
};

int main() {
    tracing = true;
    std::printf("shared_ptr<Big>(new Big):\n");
    {
        std::shared_ptr<Big> p(new Big);
    }
    std::printf("make_shared<Big>():\n");
    {
        auto p = std::make_shared<Big>();
    }
    std::printf("make_shared<Big>() with a weak_ptr that outlives it:\n");
    {
        std::weak_ptr<Big> w;
        {
            auto p = std::make_shared<Big>();
            w = p;
            std::printf("    -- last shared_ptr goes away\n");
        }
        std::printf("    -- weak_ptr goes away\n");
    }
    tracing = false;
}
