// A minimal allocator: the containers ask it for memory, and we log each request.
#include <cstdio>
#include <list>
#include <new>
#include <vector>

template <class T>
struct LogAlloc {
    using value_type = T;

    LogAlloc() = default;
    template <class U> LogAlloc(const LogAlloc<U>&) noexcept {}   // allows rebinding

    T* allocate(std::size_t n) {
        std::printf("  allocate   %3zu x %2zu bytes\n", n, sizeof(T));
        return static_cast<T*>(::operator new(n * sizeof(T)));
    }
    void deallocate(T* p, std::size_t n) noexcept {
        std::printf("  deallocate %3zu x %2zu bytes\n", n, sizeof(T));
        ::operator delete(p, n * sizeof(T));
    }
};
template <class T, class U>
bool operator==(const LogAlloc<T>&, const LogAlloc<U>&) { return true; }

int main() {
    std::puts("vector<int, LogAlloc<int>>, 9 push_back:");
    {
        std::vector<int, LogAlloc<int>> v;
        for (int i = 0; i < 9; ++i) v.push_back(i);
    }
    std::puts("list<int, LogAlloc<int>>, 2 push_back:");
    {
        std::list<int, LogAlloc<int>> l;
        l.push_back(1);
        l.push_back(2);
    }
}
