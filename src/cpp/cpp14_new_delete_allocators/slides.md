<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell on x86-64 with g++ and C++20. These outputs are from **g++ 13.3** with libstdc++ 13 on Ubuntu 24.04.

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Every program is standalone. Allocation sizes and counts below are **libstdc++** numbers; other standard libraries (libc++, MSVC) choose differently. Addresses change on every run.

---

## A new expression, step by step

```cpp new_expr.cpp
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
```

---

## new = operator new + constructor

```sh
g++ -std=c++20 -O2 -Wall new_expr.cpp -o new_expr && ./new_expr
```

```output
new Widget(1):
  Widget::operator new(4) -> 0x5cc16db932c0
  Widget(1) at 0x5cc16db932c0
delete w:
  ~Widget(1)
  Widget::operator delete(0x5cc16db932c0)
new Widget(-1):
  Widget::operator new(4) -> 0x5cc16db932c0
  Widget(-1) at 0x5cc16db932c0
  Widget::operator delete(0x5cc16db932c0)
  caught: negative id
```

- `new Widget(1)`: first **operator new** (raw 4 bytes), then the **constructor** at that address
- `delete w`: first the **destructor**, then **operator delete**
- the constructor of `Widget(-1)` throws: the compiler calls `operator delete` for you, no leak, and no destructor (the object never existed)

---

## Count every allocation

Replacing the global `operator new` and `operator delete` catches every heap allocation in the program.

```cpp count.cpp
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
```

---

## What the standard library allocates

```sh
g++ -std=c++20 -O2 -Wall -Wno-mismatched-new-delete count.cpp -o count && ./count
```

(`-Wno-mismatched-new-delete`: GCC 13 flags the `free()` inside our replacement `operator delete` after inlining it; the malloc/free pairs are correct here.)

```output
string, 15 chars                      0 allocs       0 bytes
string, 16 chars                      1 allocs      17 bytes
vector<int>: 1000 push_back          11 allocs    8188 bytes
vector<int>: reserve + 1000 push      1 allocs    4000 bytes
list<int>: 1000 push_back          1000 allocs   24000 bytes
map<int,int>: 1000 inserts         1000 allocs   40000 bytes
shared_ptr<int>(new int)              2 allocs      28 bytes
make_shared<int>                      1 allocs      24 bytes
function, captures 8 bytes            0 allocs       0 bytes
function, captures 32 bytes           1 allocs      32 bytes
pmr::vector<int>, 16 KiB on stack     0 allocs       0 bytes
```

- 15 chars fit in the string itself (**small string optimization**); 16 chars need 17 bytes (text + null)
- `push_back` without `reserve`: **11** reallocations (1, 2, 4, ... 1024 ints); with `reserve`: 1
- `list` and `map`: one allocation **per node** (24 and 40 bytes)
- `shared_ptr(new int)` = 2 (int + control block); `make_shared` = 1 for both
- `std::function` stores small captures inline; 32 bytes go to the heap
- pmr with a stack buffer: **0** heap allocations

---

## Placement new

```cpp placement.cpp
// Placement new: construct an object in memory you already have.
#include <cstddef>
#include <cstdio>
#include <memory>
#include <new>
#include <string>
#include <vector>

struct Point {
    double x, y;
    Point(double a, double b) : x(a), y(b) { std::printf("  Point(%g, %g)\n", x, y); }
    ~Point() { std::puts("  ~Point()"); }
};

int main() {
    alignas(Point) std::byte buf[sizeof(Point)];       // raw storage, no object yet

    Point* p = new (buf) Point(1.5, 2.5);              // construct in place: no allocation
    std::printf("buf=%p p=%p same=%d\n", static_cast<void*>(buf), static_cast<void*>(p),
                static_cast<void*>(buf) == static_cast<void*>(p));
    p->~Point();                                       // destroy by hand, never delete

    Point* q = std::construct_at(reinterpret_cast<Point*>(buf), 3.0, 4.0);   // C++20 spelling
    std::destroy_at(q);

    // the same idea is how std::vector builds elements in its spare capacity
    std::vector<std::string> v;
    v.reserve(4);
    std::printf("size=%zu capacity=%zu\n", v.size(), v.capacity());
}
```

```sh
g++ -std=c++20 -O2 -Wall placement.cpp -o placement && ./placement
```

```output
  Point(1.5, 2.5)
buf=0x7ffe459414c0 p=0x7ffe459414c0 same=1
  ~Point()
  Point(3, 4)
  ~Point()
size=0 capacity=4
```

- `new (buf) Point(...)` constructs in memory you already own: same address, no allocation
- destroy it by hand with `p->~Point()` or `std::destroy_at`, never `delete`
- `std::construct_at` is the C++20 spelling of the same thing
- `reserve(4)` gives capacity 4 but size 0: `vector` placement-constructs elements in that space later

---

## Over-aligned types

```cpp align.cpp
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
```

---

## align_val_t, and an omitted allocation

```sh
g++ -std=c++20 -O2 -Wall -Wno-mismatched-new-delete align.cpp -o align && ./align
g++ -std=c++20 -O0 align.cpp -o align && ./align
```

```output
__STDCPP_DEFAULT_NEW_ALIGNMENT__ = 16
alignof(Plain) = 8, alignof(CacheLine) = 64
new Plain:
new CacheLine:
  operator new(64, align_val_t{64})
CacheLine address % 64 = 0
```

```output
__STDCPP_DEFAULT_NEW_ALIGNMENT__ = 16
alignof(Plain) = 8, alignof(CacheLine) = 64
new Plain:
  operator new(64)
new CacheLine:
  operator new(64, align_val_t{64})
CacheLine address % 64 = 0
```

- default `new` alignment is **16**; `alignas(64)` is more, so C++17 calls `operator new(64, align_val_t{64})`
- the address is a multiple of 64, from `aligned_alloc`
- at `-O2`, `new Plain` prints **nothing**: the object is never used, and since C++14 the compiler may omit the allocation. At `-O0` the call is there

---

## An allocator

```cpp alloc.cpp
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
```

```sh
g++ -std=c++20 -O2 -Wall alloc.cpp -o alloc && ./alloc
```

```output
vector<int, LogAlloc<int>>, 9 push_back:
  allocate     1 x  4 bytes
  allocate     2 x  4 bytes
  deallocate   1 x  4 bytes
  allocate     4 x  4 bytes
  deallocate   2 x  4 bytes
  allocate     8 x  4 bytes
  deallocate   4 x  4 bytes
  allocate    16 x  4 bytes
  deallocate   8 x  4 bytes
  deallocate  16 x  4 bytes
list<int, LogAlloc<int>>, 2 push_back:
  allocate     1 x 24 bytes
  allocate     1 x 24 bytes
  deallocate   1 x 24 bytes
  deallocate   1 x 24 bytes
```

- `vector` asks for 1, 2, 4, 8, 16 ints, freeing the old block after each move
- `list` never asks for an `int`: it **rebinds** the allocator to its node type (24 bytes: two pointers + the int)
- that is why the converting constructor `LogAlloc(const LogAlloc<U>&)` is needed

---

## Mistakes: mismatched delete, failed allocation

```cpp mismatch.cpp
// new[] must be paired with delete[], and new with delete.
// And allocation can fail: by throwing, or by returning null with nothrow.
#include <cstdio>
#include <new>

int main() {
    int* a = new int[10];
    delete a;                         // wrong: should be delete[] a

    const std::size_t n = 1ULL << 44; // 2^44 ints = 64 TiB
    int* huge = new (std::nothrow) int[n];
    std::printf("nothrow new returned %p\n", static_cast<void*>(huge));
    try {
        int* h2 = new int[n];
        std::printf("got %p\n", static_cast<void*>(h2));   // the pointer escapes
        delete[] h2;
    } catch (const std::bad_alloc& e) {
        std::printf("caught %s\n", e.what());
    }
}
```

```sh
g++ -std=c++20 -O2 -Wall mismatch.cpp -o mismatch && ./mismatch
```

```output
mismatch.cpp: In function ‘int main()’:
mismatch.cpp:8:12: warning: ‘void operator delete(void*, std::size_t)’ called on pointer returned from a mismatched allocation function [-Wmismatched-new-delete]
    8 |     delete a;                         // wrong: should be delete[] a
      |            ^
mismatch.cpp:7:24: note: returned from ‘void* operator new [](std::size_t)’
    7 |     int* a = new int[10];
      |                        ^
nothrow new returned (nil)
caught std::bad_alloc
```

- `new[]` must be paired with `delete[]`; g++ warns, but the program runs (undefined behaviour)
- 64 TiB: `new (std::nothrow)` returns a **null** pointer, plain `new` throws **std::bad_alloc** (never null)

---

## AddressSanitizer catches the mismatch

```sh
g++ -std=c++20 -O1 -g -fsanitize=address mismatch.cpp -o mismatch && ./mismatch 2>&1 | head -12
```

```output
=================================================================
==2710==ERROR: AddressSanitizer: alloc-dealloc-mismatch (operator new [] vs operator delete) on 0x504000000010
    #0 0x7ef1490ff5e8 in operator delete(void*, unsigned long) ../../../../src/libsanitizer/asan/asan_new_delete.cpp:164
    #1 0x5fc9132a4304 in main /tmp/sl_cpp14_new_delete_allocators/mismatch.cpp:8
    #2 0x7ef14882a1c9 in __libc_start_call_main ../sysdeps/nptl/libc_start_call_main.h:58
    #3 0x7ef14882a28a in __libc_start_main_impl ../csu/libc-start.c:360
    #4 0x5fc9132a4224 in _start (/tmp/sl_cpp14_new_delete_allocators/mismatch+0x1224) (BuildId: a5ba2356abed2f11d130f21fdab964153d14df80)

0x504000000010 is located 0 bytes inside of 40-byte region [0x504000000010,0x504000000038)
allocated by thread T0 here:
    #0 0x7ef1490fe6c8 in operator new[](unsigned long) ../../../../src/libsanitizer/asan/asan_new_delete.cpp:98
    #1 0x5fc9132a42f7 in main /tmp/sl_cpp14_new_delete_allocators/mismatch.cpp:7
```

- **alloc-dealloc-mismatch**: `operator new []` at line 7 freed with `operator delete` at line 8
- (your paths, addresses and BuildId will differ)

---

## Cheat sheet

- a **new expression** = `operator new` (raw memory) + constructor; `delete` = destructor + `operator delete`
- if the constructor throws, the memory is freed for you
- you can replace the global `operator new`/`delete` to count or trace allocations
- `new[]` pairs with `delete[]`, `new` with `delete`, `malloc` with `free`; never mix
- plain `new` throws `std::bad_alloc`; only `new (std::nothrow)` returns null
- **placement new** / `std::construct_at` constructs in existing storage; destroy by hand
- types above 16-byte alignment use the `align_val_t` overloads (C++17)
- containers allocate through an **allocator**, rebound to their node type; `std::pmr` picks the memory at run time
- `reserve` and `make_shared` save allocations; the compiler may omit unused ones

Next: **cpp15**, std::vector internals.
