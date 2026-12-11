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

Every program is standalone. Growth factors and member names are **libstdc++** details (libc++ and MSVC differ). Addresses and timings change on every run.

---

## A vector is three pointers

```cpp layout.cpp
// cpp15: what a std::vector object is. Peeking at the three pointers is a
// libstdc++ implementation detail, shown only to learn; never do this in real code.
#include <cstdio>
#include <cstring>
#include <vector>

int main() {
    std::vector<int> v;
    std::printf("sizeof(std::vector<int>)    = %zu\n", sizeof v);
    std::printf("sizeof(std::vector<double>) = %zu\n", sizeof(std::vector<double>));
    std::printf("empty: size=%zu capacity=%zu data=%p\n", v.size(), v.capacity(), (void*)v.data());

    v = {10, 20, 30};
    v.reserve(8);
    void* p[3];
    std::memcpy(p, (void*)&v, sizeof p);   // the object's bytes: three pointers
    std::printf("size=%zu capacity=%zu data()=%p\n", v.size(), v.capacity(), (void*)v.data());
    std::printf("_M_start          = %p\n", p[0]);
    std::printf("_M_finish         = %p  (start + %td ints)\n", p[1], (int*)p[1] - (int*)p[0]);
    std::printf("_M_end_of_storage = %p  (start + %td ints)\n", p[2], (int*)p[2] - (int*)p[0]);
}
```

```sh
g++ -std=c++20 -O2 -Wall layout.cpp -o layout && ./layout
```

```output
sizeof(std::vector<int>)    = 24
sizeof(std::vector<double>) = 24
empty: size=0 capacity=0 data=(nil)
size=3 capacity=8 data()=0x5a7a08b8d2e0
_M_start          = 0x5a7a08b8d2e0
_M_finish         = 0x5a7a08b8d2ec  (start + 3 ints)
_M_end_of_storage = 0x5a7a08b8d300  (start + 8 ints)
```

- 24 bytes for any element type: three pointers, **start**, **finish**, **end of storage**
- an empty vector allocates nothing: `data()` is null
- `size()` = finish - start (3), `capacity()` = end of storage - start (8)

---

## Growth: capacity doubles

```cpp grow.cpp
// cpp15: watch a vector grow. Prints a line whenever push_back reallocated.
#include <cstdio>
#include <cstdlib>
#include <vector>

static void grow(std::size_t n, bool verbose) {
    std::vector<int> v;
    std::size_t reallocs = 0, relocated = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const int* old = v.data();
        std::size_t cap = v.capacity(), size = v.size();
        v.push_back(int(i));
        if (v.capacity() != cap) {
            ++reallocs;
            relocated += size;                 // every old element went to the new buffer
            if (verbose)
                std::printf("push %3zu: capacity %3zu -> %3zu, data %14p -> %p\n",
                            i + 1, cap, v.capacity(), (const void*)old, (const void*)v.data());
        }
    }
    std::printf("%zu push_backs: %zu reallocations, %zu elements relocated (%.2f per push)\n",
                n, reallocs, relocated, double(relocated) / double(n));
}

int main(int argc, char** argv) {
    if (argc > 1) {
        grow(std::strtoul(argv[1], nullptr, 10), false);
        return 0;
    }
    grow(100, true);
}
```

```sh
g++ -std=c++20 -O2 -Wall grow.cpp -o grow && ./grow
./grow 1000000
```

```output
push   1: capacity   0 ->   1, data          (nil) -> 0x5d922a65d2b0
push   2: capacity   1 ->   2, data 0x5d922a65d2b0 -> 0x5d922a65e2e0
push   3: capacity   2 ->   4, data 0x5d922a65e2e0 -> 0x5d922a65d2b0
push   5: capacity   4 ->   8, data 0x5d922a65d2b0 -> 0x5d922a65e300
push   9: capacity   8 ->  16, data 0x5d922a65e300 -> 0x5d922a65e330
push  17: capacity  16 ->  32, data 0x5d922a65e330 -> 0x5d922a65e380
push  33: capacity  32 ->  64, data 0x5d922a65e380 -> 0x5d922a65e410
push  65: capacity  64 -> 128, data 0x5d922a65e410 -> 0x5d922a65e520
100 push_backs: 8 reallocations, 127 elements relocated (1.27 per push)
1000000 push_backs: 21 reallocations, 1048575 elements relocated (1.05 per push)
```

- capacity goes 1, 2, 4, 8, ... 128: libstdc++ **doubles**
- every reallocation gives a **new address**: all elements move, all pointers into the old buffer die
- elements moved per push stays near 1 even for a million pushes: `push_back` is **amortized O(1)**

---

## Iterator invalidation

```cpp invalid.cpp
// cpp15: iterator invalidation. Part 1 is undefined behaviour on purpose
// (a reference into the old buffer after a reallocation); run it under ASan.
#include <algorithm>
#include <cstdio>
#include <vector>

int main(int argc, char**) {
    if (argc == 1) {
        std::vector<int> v{1, 2, 3, 4};          // size 4, capacity 4: full
        int& first = v[0];
        std::printf("before: first=%d  &v[0]=%p\n", first, (void*)&v[0]);
        v.push_back(5);                          // reallocates: first now dangles
        std::printf("after:  &v[0]=%p\n", (void*)&v[0]);
        std::printf("first = %d   <- reads the freed old buffer\n", first);
        return 0;
    }
    // part 2: no reallocation, but the element under a pointer changes
    std::vector<int> w{10, 20, 30};
    w.reserve(8);
    int* p = &w[1];
    std::printf("p=%p *p=%d\n", (void*)p, *p);
    w.insert(w.begin(), 5);                      // fits: no reallocation, elements shift right
    std::printf("p=%p *p=%d  (same address, different element)\n", (void*)p, *p);

    // part 3: push_back of its own element at full capacity is fine
    std::vector<int> s{7, 8, 9};
    s.shrink_to_fit();
    std::printf("s: size=%zu capacity=%zu\n", s.size(), s.capacity());
    s.push_back(s[0]);
    std::printf("s.push_back(s[0]) -> back()=%d, capacity=%zu\n", s.back(), s.capacity());

    // part 4: erase while iterating, the safe way
    std::vector<int> e{1, 2, 3, 4, 5, 6};
    for (auto it = e.begin(); it != e.end();)
        it = (*it % 2 == 0) ? e.erase(it) : it + 1;
    std::vector<int> f{1, 2, 3, 4, 5, 6};
    auto n = std::erase_if(f, [](int x) { return x % 2 == 0; });
    std::printf("erase loop: %d %d %d   erase_if removed %zu: %d %d %d\n",
                e[0], e[1], e[2], n, f[0], f[1], f[2]);
}
```

---

## Run it: dangling, shifted, safe

```sh
g++ -std=c++20 -O2 -Wall invalid.cpp -o invalid && ./invalid
./invalid x
```

```output
before: first=1  &v[0]=0x5941c74fe2b0
after:  &v[0]=0x5941c74ff2e0
first = -1810074370   <- reads the freed old buffer
+ ./invalid x
p=0x58ec7ee142d4 *p=20
p=0x58ec7ee142d4 *p=10  (same address, different element)
s: size=3 capacity=3
s.push_back(s[0]) -> back()=7, capacity=6
erase loop: 1 3 5   erase_if removed 3: 1 3 5
```

- part 1: `push_back` on a full vector moved the buffer; `first` reads freed memory and prints garbage (**undefined behaviour**)
- part 2: `insert` fit in the capacity, so no move, but `p` now points at a **different element**
- part 3: `s.push_back(s[0])` at full capacity is fine: the library copies the value before freeing the old buffer
- part 4: erase with `it = e.erase(it)`, or simply `std::erase_if` (C++20)

---

## AddressSanitizer sees part 1

```sh
g++ -std=c++20 -O1 -g -fsanitize=address invalid.cpp -o invalid_asan && ./invalid_asan 2>&1 | head -14
```

```output
=================================================================
==2937==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010 at pc 0x638b6b497e65 bp 0x7ffe13f1ed80 sp 0x7ffe13f1ed70
READ of size 4 at 0x502000000010 thread T0
    #0 0x638b6b497e64 in main /tmp/sl_cpp15_vector_internals/invalid.cpp:14
    #1 0x7ef3d782a1c9 in __libc_start_call_main ../sysdeps/nptl/libc_start_call_main.h:58
    #2 0x7ef3d782a28a in __libc_start_main_impl ../csu/libc-start.c:360
    #3 0x638b6b497324 in _start (/tmp/sl_cpp15_vector_internals/invalid_asan+0x2324) (BuildId: f82ca9235fda0a73837c521db9e02c24b0d0fbf5)

0x502000000010 is located 0 bytes inside of 16-byte region [0x502000000010,0x502000000020)
freed by thread T0 here:
    #0 0x7ef3d80ff5e8 in operator delete(void*, unsigned long) ../../../../src/libsanitizer/asan/asan_new_delete.cpp:164
    #1 0x638b6b49be01 in std::__new_allocator<int>::deallocate(int*, unsigned long) /usr/include/c++/13/bits/new_allocator.h:172
    #2 0x638b6b49be01 in std::allocator<int>::deallocate(int*, unsigned long) /usr/include/c++/13/bits/allocator.h:210
    #3 0x638b6b49be01 in std::allocator_traits<std::allocator<int> >::deallocate(std::allocator<int>&, int*, unsigned long) /usr/include/c++/13/bits/alloc_traits.h:517
```

- **heap-use-after-free** at line 14 (`first` is read), on the 16-byte old buffer (4 ints)
- the buffer was freed by `allocator<int>::deallocate` during the reallocation
- (your paths, addresses and BuildId will differ)

---

## reserve, resize, clear, shrink_to_fit

```cpp reserve.cpp
// cpp15: reserve, resize, clear, shrink_to_fit, and the reserve-in-a-loop trap.
#include <chrono>
#include <cstdio>
#include <vector>

using Clock = std::chrono::steady_clock;

static double ms(Clock::time_point a, Clock::time_point b) {
    return std::chrono::duration<double, std::milli>(b - a).count();
}

int main() {
    std::vector<int> a, b;
    a.reserve(5);
    b.resize(5);
    std::printf("reserve(5): size=%zu capacity=%zu\n", a.size(), a.capacity());
    std::printf("resize(5):  size=%zu capacity=%zu  b[4]=%d\n", b.size(), b.capacity(), b[4]);

    std::vector<int> c(1000000, 1);
    c.clear();
    std::printf("after clear():         size=%zu capacity=%zu\n", c.size(), c.capacity());
    c.shrink_to_fit();
    std::printf("after shrink_to_fit(): size=%zu capacity=%zu\n", c.size(), c.capacity());

    // the trap: reserve(size() + 1) before each push_back
    const std::size_t n = 30000;
    for (int mode = 0; mode < 2; ++mode) {
        std::vector<int> v;
        std::size_t reallocs = 0;
        auto t0 = Clock::now();
        for (std::size_t i = 0; i < n; ++i) {
            std::size_t cap = v.capacity();
            if (mode == 1) v.reserve(v.size() + 1);   // exact: defeats geometric growth
            v.push_back(int(i));
            reallocs += v.capacity() != cap;
        }
        auto t1 = Clock::now();
        std::printf("%-26s %zu pushes: %5zu reallocations, %8.3f ms\n",
                    mode ? "reserve(size()+1) each:" : "plain push_back:", n, reallocs, ms(t0, t1));
    }
}
```

```sh
g++ -std=c++20 -O2 -Wall reserve.cpp -o reserve && ./reserve
```

```output
reserve(5): size=0 capacity=5
resize(5):  size=5 capacity=5  b[4]=0
after clear():         size=0 capacity=1000000
after shrink_to_fit(): size=0 capacity=0
plain push_back:           30000 pushes:    16 reallocations,    0.226 ms
reserve(size()+1) each:    30000 pushes: 30000 reallocations,   36.051 ms
```

- `reserve(5)`: capacity only, size stays **0**; `resize(5)`: five value-initialized elements (0)
- `clear()` keeps the memory; `shrink_to_fit()` (a request, not a guarantee) gave it back here
- `reserve(size()+1)` before each push defeats doubling: **30000** reallocations and much slower (times vary)

---

## The reserve-vs-resize bug

```cpp oob.cpp
// cpp15: the reserve-vs-resize mistake. reserve() gives capacity, not elements,
// so v[0] below is out of bounds (undefined behaviour). With -D_GLIBCXX_ASSERTIONS
// libstdc++ checks operator[] and aborts instead.
#include <cstdio>
#include <vector>

int main() {
    std::vector<int> v;
    v.reserve(5);
    v[0] = 42;                                   // bug: size() is 0
    std::printf("v[0] = %d, size = %zu\n", v[0], v.size());
}
```

```sh
g++ -std=c++20 -O2 -Wall oob.cpp -o oob && ./oob
g++ -std=c++20 -O2 -Wall -D_GLIBCXX_ASSERTIONS oob.cpp -o oob && ./oob
```

```output
v[0] = 42, size = 0
/usr/include/c++/13/bits/stl_vector.h:1128: constexpr std::vector<_Tp, _Alloc>::reference std::vector<_Tp, _Alloc>::operator[](size_type) [with _Tp = int; _Alloc = std::allocator<int>; reference = int&; size_type = long unsigned int]: Assertion '__n < this->size()' failed.
Aborted (core dumped)
```

- without checks it "works": prints 42 with **size 0**. That is undefined behaviour, not success
- `-D_GLIBCXX_ASSERTIONS` makes `operator[]` check the index and abort; use it in debug and test builds

---

## Ten million ints, three ways

```cpp timing.cpp
// cpp15: filling a vector of 10 million ints three ways. Timings vary per run.
#include <chrono>
#include <cstdio>
#include <vector>

using Clock = std::chrono::steady_clock;

int main() {
    const int n = 10'000'000;
    long sink = 0;
    for (int mode = 0; mode < 3; ++mode) {
        auto t0 = Clock::now();
        std::vector<int> v;
        if (mode == 0) {
            for (int i = 0; i < n; ++i) v.push_back(i);
        } else if (mode == 1) {
            v.reserve(n);
            for (int i = 0; i < n; ++i) v.push_back(i);
        } else {
            v.resize(n);
            for (int i = 0; i < n; ++i) v[i] = i;
        }
        auto t1 = Clock::now();
        sink += v[n / 2];
        static const char* name[] = {"push_back, no reserve", "reserve(n) + push_back", "resize(n) + v[i] = i"};
        std::printf("%-24s %7.2f ms\n", name[mode],
                    std::chrono::duration<double, std::milli>(t1 - t0).count());
    }
    return sink == 0;
}
```

```sh
g++ -std=c++20 -O2 -Wall timing.cpp -o timing && ./timing && ./timing && ./timing
```

```output
push_back, no reserve      62.12 ms
reserve(n) + push_back     20.64 ms
resize(n) + v[i] = i       21.92 ms
push_back, no reserve      54.85 ms
reserve(n) + push_back     23.08 ms
resize(n) + v[i] = i       21.64 ms
push_back, no reserve      60.49 ms
reserve(n) + push_back     21.74 ms
resize(n) + v[i] = i       23.67 ms
```

- growing without `reserve` is about **2.5-3x slower** here: it reallocates about 25 times, copying everything each time
- `reserve(n)` + `push_back` and `resize(n)` + assignment are about the same
- numbers are from one run in WSL; yours will differ

---

## vector of bool: packed bits, not bools

```cpp vbool.cpp
// cpp15: std::vector<bool> is a packed specialization, not a vector of bools.
#include <cstdio>
#include <type_traits>
#include <vector>

int main() {
    std::vector<bool> vb(1000);
    std::vector<char> vc(1000);
    std::printf("vector<bool>(1000): capacity=%zu, packed into %zu words of %zu bytes\n",
                vb.capacity(), (vb.capacity() + 63) / 64, sizeof(unsigned long));
    std::printf("vector<char>(1000): capacity=%zu bytes\n", vc.capacity());
    auto r = vb[3];                              // not a bool&: a proxy object
    std::printf("decltype(vb[3]) is bool&? %d   sizeof proxy = %zu\n",
                (int)std::is_same_v<decltype(vb[3]), bool&>, sizeof r);
    r = true;
    std::printf("after r = true: vb[3] = %d\n", (int)vb[3]);
    // bool* p = &vb[3];   // error: no conversion from proxy* to bool*
}
```

```sh
g++ -std=c++20 -O2 -Wall vbool.cpp -o vbool && ./vbool
```

```output
vector<bool>(1000): capacity=1024, packed into 16 words of 8 bytes
vector<char>(1000): capacity=1000 bytes
decltype(vb[3]) is bool&? 0   sizeof proxy = 16
after r = true: vb[3] = 1
```

- one **bit** per element, packed into 64-bit words: 1000 bools take 16 words (128 bytes) vs 1000 bytes for `char`
- `vb[3]` is not a `bool&` but a 16-byte **proxy** (word pointer + bit offset); writing through it sets the bit
- you cannot take a `bool*` to an element; use `vector<char>` or `std::bitset` when that matters

---

## Cheat sheet

- a vector is **three pointers**: start, finish, end of storage; size and capacity are differences
- libstdc++ **doubles** capacity, so `push_back` is amortized O(1)
- any reallocation **invalidates** every pointer, reference and iterator into the vector
- `insert`/`erase` without reallocation still invalidate everything from that position on
- `reserve(n)` = capacity, no elements; `resize(n)` = elements; `v[i]` past `size()` is UB
- `clear()` keeps capacity; `shrink_to_fit()` may release it
- never `reserve(size()+1)` in a loop: it defeats geometric growth
- build tests with `-D_GLIBCXX_ASSERTIONS` and `-fsanitize=address`
- `vector<bool>` is a packed bit array with proxy references

Next: **cpp16**, templates.
