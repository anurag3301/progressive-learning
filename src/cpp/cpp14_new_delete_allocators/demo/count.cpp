// Count every heap allocation by replacing the global operator new and delete.
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <list>
#include <map>
#include <memory>
#include <memory_resource>
#include <new>
#include <string>
#include <vector>

static std::size_t g_allocs = 0, g_bytes = 0;

void* operator new(std::size_t n) {
    ++g_allocs;
    g_bytes += n;
    if (void* p = std::malloc(n ? n : 1))
        return p;
    throw std::bad_alloc{};
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

struct Counter {                     // prints the allocations made inside one scope
    const char* what;
    std::size_t a0 = g_allocs, b0 = g_bytes;
    ~Counter() { std::printf("%-34s %4zu allocs %7zu bytes\n", what, g_allocs - a0, g_bytes - b0); }
};

int main() {
    {
        Counter c{"string, 15 chars"};
        std::string s(15, 'x');
    }
    {
        Counter c{"string, 16 chars"};
        std::string s(16, 'x');
    }
    {
        Counter c{"vector<int>: 1000 push_back"};
        std::vector<int> v;
        for (int i = 0; i < 1000; ++i) v.push_back(i);
    }
    {
        Counter c{"vector<int>: reserve + 1000 push"};
        std::vector<int> v;
        v.reserve(1000);
        for (int i = 0; i < 1000; ++i) v.push_back(i);
    }
    {
        Counter c{"list<int>: 1000 push_back"};
        std::list<int> l;
        for (int i = 0; i < 1000; ++i) l.push_back(i);
    }
    {
        Counter c{"map<int,int>: 1000 inserts"};
        std::map<int, int> m;
        for (int i = 0; i < 1000; ++i) m[i] = i;
    }
    {
        Counter c{"shared_ptr<int>(new int)"};
        std::shared_ptr<int> p(new int(1));
    }
    {
        Counter c{"make_shared<int>"};
        auto p = std::make_shared<int>(1);
    }
    {
        Counter c{"function, captures 8 bytes"};
        long a = 1;
        std::function<long()> f = [a] { return a; };
    }
    {
        Counter c{"function, captures 32 bytes"};
        long a = 1, b = 2, d = 3, e = 4;
        std::function<long()> f = [a, b, d, e] { return a + b + d + e; };
    }
    {
        Counter c{"pmr::vector<int>, 16 KiB on stack"};
        std::byte buf[16384];
        std::pmr::monotonic_buffer_resource pool(buf, sizeof buf);
        std::pmr::vector<int> v(&pool);
        for (int i = 0; i < 1000; ++i) v.push_back(i);
    }
}
