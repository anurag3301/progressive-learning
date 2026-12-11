<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ (C++20). These outputs are from Ubuntu 24.04 on x86-64:

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Each program is one self-contained `.cpp` file, built with `-std=c++20 -O2 -Wall`. Some details (what a moved-from `std::string` holds, vector growth factors) are libstdc++ behaviour.

---

## What a copy costs, what a move costs

```cpp cost.cpp
// What a deep copy costs compared with a move: a vector of one million strings.
#include <chrono>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

using Clock = std::chrono::steady_clock;

static double ms(Clock::time_point a, Clock::time_point b) {
    return std::chrono::duration<double, std::milli>(b - a).count();
}

int main() {
    std::vector<std::string> src;
    for (int i = 0; i < 1000000; ++i)
        src.push_back("a string long enough to need the heap #" + std::to_string(i));

    auto t0 = Clock::now();
    std::vector<std::string> copy = src;              // 1M allocations + memcpy
    auto t1 = Clock::now();
    std::vector<std::string> moved = std::move(src);  // swaps three pointers
    auto t2 = Clock::now();

    std::printf("copy: %8.3f ms  (%zu strings)\n", ms(t0, t1), copy.size());
    std::printf("move: %8.3f ms  (%zu strings, source now %zu)\n", ms(t1, t2), moved.size(), src.size());
}
```

```sh
g++ -std=c++20 -O2 cost.cpp -o cost && ./cost && ./cost && ./cost
```

```output
copy:   89.891 ms  (1000000 strings)
move:    0.000 ms  (1000000 strings, source now 0)
copy:  116.723 ms  (1000000 strings)
move:    0.000 ms  (1000000 strings, source now 0)
copy:  113.932 ms  (1000000 strings)
move:    0.000 ms  (1000000 strings, source now 0)
```

- the copy makes a million heap allocations: around 0.1 s here (your timings will differ)
- the move hands over three pointers: constant time, below the print's resolution; the source is left empty

---

## A class that owns a buffer

```cpp mystr.cpp
// A tiny string-like class that owns a heap buffer, to show what copy and move do.
#include <cstdio>
#include <cstring>
#include <utility>

class Str {
    char* data_;
    std::size_t len_;
public:
    explicit Str(const char* s) : len_(std::strlen(s)) {
        data_ = new char[len_ + 1];
        std::memcpy(data_, s, len_ + 1);
    }
    ~Str() { delete[] data_; }

    // copy: allocate a new buffer and copy every byte
    Str(const Str& o) : data_(new char[o.len_ + 1]), len_(o.len_) {
        std::memcpy(data_, o.data_, len_ + 1);
        std::puts("copy ctor");
    }
    // move: steal the pointer, leave the source empty
    Str(Str&& o) noexcept : data_(o.data_), len_(o.len_) {
        o.data_ = nullptr;
        o.len_ = 0;
        std::puts("move ctor");
    }
    Str& operator=(const Str& o) {
        if (this != &o) {
            Str tmp(o);             // copy first (may throw)
            std::swap(data_, tmp.data_);
            std::swap(len_, tmp.len_);
        }
        std::puts("copy assign");
        return *this;
    }
    Str& operator=(Str&& o) noexcept {
        if (this != &o) {
            delete[] data_;         // free what we own
            data_ = std::exchange(o.data_, nullptr);
            len_ = std::exchange(o.len_, 0);
        }
        std::puts("move assign");
        return *this;
    }
    const void* ptr() const { return data_; }
    std::size_t size() const { return len_; }
};

int main() {
    Str a("hello, move semantics");
    std::printf("a: buf=%p len=%zu\n", a.ptr(), a.size());

    Str b = a;                      // lvalue: copy
    std::printf("b: buf=%p len=%zu\n", b.ptr(), b.size());

    Str c = std::move(a);           // rvalue: move
    std::printf("c: buf=%p len=%zu\n", c.ptr(), c.size());
    std::printf("a: buf=%p len=%zu\n", a.ptr(), a.size());

    b = std::move(c);               // move assignment
    std::printf("b: buf=%p len=%zu\n", b.ptr(), b.size());
    std::printf("c: buf=%p len=%zu\n", c.ptr(), c.size());

    a = b;                          // copy assignment into a moved-from object
    std::printf("a: buf=%p len=%zu\n", a.ptr(), a.size());
}
```

---

## Follow the buffer address

```sh
g++ -std=c++20 -O2 -Wall mystr.cpp -o mystr && ./mystr
```

```output
a: buf=0x5db0e437f2b0 len=21
copy ctor
b: buf=0x5db0e43802e0 len=21
move ctor
c: buf=0x5db0e437f2b0 len=21
a: buf=(nil) len=0
move assign
b: buf=0x5db0e437f2b0 len=21
c: buf=(nil) len=0
copy ctor
copy assign
a: buf=0x5db0e43802e0 len=21
```

- the copy gets a **new** buffer (`...02e0`); the move takes `a`'s buffer (`...f2b0`) and leaves `a` empty
- move assignment passes the same buffer on to `b` (b's old buffer is freed)
- copy assignment into the moved-from `a` works: copy-and-swap prints `copy ctor` then `copy assign`
- addresses change on every run; compare them with each other, not with these

---

## What standard types leave behind

```cpp moved_from.cpp
// What is left in standard objects after a move (libstdc++, GCC 13).
#include <cstdio>
#include <memory>
#include <string>
#include <utility>
#include <vector>

int main() {
    std::string shortS = "hi";                                  // fits in the SSO buffer
    std::string longS = "this string is too long for SSO";      // heap allocated
    std::string t1 = std::move(shortS);
    std::string t2 = std::move(longS);
    std::printf("short after move: size=%zu \"%s\"\n", shortS.size(), shortS.c_str());
    std::printf("long  after move: size=%zu \"%s\"\n", longS.size(), longS.c_str());

    std::vector<int> v{1, 2, 3};
    std::vector<int> w = std::move(v);
    std::printf("vector after move: size=%zu\n", v.size());

    auto p = std::make_unique<int>(42);
    auto q = std::move(p);
    std::printf("unique_ptr after move: %s\n", p ? "non-null" : "null");

    int i = 7;
    int j = std::move(i);                                       // an int just copies
    std::printf("int after move: i=%d j=%d\n", i, j);

    // a moved-from object is valid: we may assign to it and use it again
    longS = "reused";
    std::printf("reassigned: \"%s\"\n", longS.c_str());
}
```

```sh
g++ -std=c++20 -O2 -Wall moved_from.cpp -o moved_from && ./moved_from
```

```output
short after move: size=0 ""
long  after move: size=0 ""
vector after move: size=0
unique_ptr after move: null
int after move: i=7 j=7
reassigned: "reused"
```

- libstdc++ leaves strings and vectors empty; the standard only promises **valid but unspecified** (except `unique_ptr`, guaranteed null)
- "moving" an `int` is a copy: `i` is still 7
- safe things to do with a moved-from object: destroy it or assign a new value

---

## std::move moves nothing

```cpp nomove.cpp
// std::move is only a cast to an rvalue reference. It moves nothing by itself.
#include <cstdio>
#include <string>
#include <type_traits>
#include <utility>

int main() {
    std::string s = "a string that lives on the heap!";
    static_assert(std::is_same_v<decltype(std::move(s)), std::string&&>);

    std::move(s);                                  // a cast, result discarded
    std::printf("after std::move(s);      s.size() = %zu\n", s.size());

    std::string&& r = std::move(s);                // binds a reference, still no move
    std::printf("after string&& r = ...;  s.size() = %zu\n", s.size());

    std::string t = std::move(s);                  // the move constructor does the work
    std::printf("after string t = ...;    s.size() = %zu, t.size() = %zu\n", s.size(), t.size());

    const std::string cs = "a const string can never be moved from";
    std::string u = std::move(cs);                 // const string&& -> picks the copy ctor
    std::printf("const source:            cs.size() = %zu, u.size() = %zu\n", cs.size(), u.size());
    (void)r;
}
```

---

## std::move moves nothing: run

```sh
g++ -std=c++20 -O2 -Wall nomove.cpp -o nomove && ./nomove
```

```output
nomove.cpp: In function ‘int main()’:
nomove.cpp:11:14: warning: ignoring return value of ‘constexpr typename std::remove_reference<_Tp>::type&& std::move(_Tp&&) [with _Tp = __cxx11::basic_string<char>&; typename remove_reference<_Tp>::type = __cxx11::basic_string<char>]’, declared with attribute ‘nodiscard’ [-Wunused-result]
   11 |     std::move(s);                                  // a cast, result discarded
      |     ~~~~~~~~~^~~
after std::move(s);      s.size() = 32
after string&& r = ...;  s.size() = 32
after string t = ...;    s.size() = 0, t.size() = 32
const source:            cs.size() = 38, u.size() = 38
```

(trimmed: the warning's "In file included from" lines and its note are left out.)

- `std::move(s)` is a cast to `std::string&&`, marked `[[nodiscard]]`; on its own it does nothing
- binding it to a reference doesn't move either; only constructing `t` calls the move constructor
- `std::move` of a **const** string picks the copy constructor: `cs` keeps all 38 characters

---

## Counting copies while a vector grows

```cpp growth.cpp
// Count copies and moves while a std::vector grows, with and without noexcept.
#include <cstdio>
#include <type_traits>
#include <vector>

struct Stats { long copies = 0, moves = 0; };

template <bool NoExcept>
struct Counted {
    static inline Stats st;
    int v;
    Counted(int x) : v(x) {}
    Counted(const Counted& o) : v(o.v) { ++st.copies; }
    Counted(Counted&& o) noexcept(NoExcept) : v(o.v) { ++st.moves; }
};

template <bool NoExcept>
void grow(const char* name, int n, bool verbose) {
    using C = Counted<NoExcept>;
    std::printf("%s  (is_nothrow_move_constructible = %d)\n", name,
                (int)std::is_nothrow_move_constructible_v<C>);
    std::vector<C> v;
    for (int i = 0; i < n; ++i) {
        auto cap = v.capacity();
        Stats before = C::st;
        v.push_back(C(i));          // the new element itself is moved in
        if (verbose && v.capacity() != cap)
            std::printf("  push %2d: capacity %2zu -> %2zu, old elements: %ld copied, %ld moved\n",
                        i + 1, cap, v.capacity(), C::st.copies - before.copies,
                        C::st.moves - before.moves - 1);
    }
    std::printf("  total for %d push_backs: %ld copies, %ld moves\n", n, C::st.copies, C::st.moves);
    C::st = {};
}

int main(int argc, char**) {
    int n = argc > 1 ? 1000000 : 17;
    bool verbose = argc == 1;
    grow<true>("move ctor noexcept", n, verbose);
    grow<false>("move ctor may throw", n, verbose);
}
```

The only difference between the two types is `noexcept(NoExcept)` on the move constructor. Neither ever throws.

---

## noexcept decides: move or copy

```sh
g++ -std=c++20 -O2 -Wall growth.cpp -o growth && ./growth
```

```output
move ctor noexcept  (is_nothrow_move_constructible = 1)
  push  1: capacity  0 ->  1, old elements: 0 copied, 0 moved
  push  2: capacity  1 ->  2, old elements: 0 copied, 1 moved
  push  3: capacity  2 ->  4, old elements: 0 copied, 2 moved
  push  5: capacity  4 ->  8, old elements: 0 copied, 4 moved
  push  9: capacity  8 -> 16, old elements: 0 copied, 8 moved
  push 17: capacity 16 -> 32, old elements: 0 copied, 16 moved
  total for 17 push_backs: 0 copies, 48 moves
move ctor may throw  (is_nothrow_move_constructible = 0)
  push  1: capacity  0 ->  1, old elements: 0 copied, 0 moved
  push  2: capacity  1 ->  2, old elements: 1 copied, 0 moved
  push  3: capacity  2 ->  4, old elements: 2 copied, 0 moved
  push  5: capacity  4 ->  8, old elements: 4 copied, 0 moved
  push  9: capacity  8 -> 16, old elements: 8 copied, 0 moved
  push 17: capacity 16 -> 32, old elements: 16 copied, 0 moved
  total for 17 push_backs: 31 copies, 17 moves
```

- capacity doubles: 1, 2, 4, 8, 16, 32
- with `noexcept`, every reallocation **moves** the old elements; without it, it **copies** them (31 copies)
- the new element is always moved in (17 moves): `push_back` keeps its strong exception guarantee by only relocating with moves that can't throw

---

## A million push_backs

```sh
./growth big
```

```output
move ctor noexcept  (is_nothrow_move_constructible = 1)
  total for 1000000 push_backs: 0 copies, 2048575 moves
move ctor may throw  (is_nothrow_move_constructible = 0)
  total for 1000000 push_backs: 1048575 copies, 1000000 moves
```

- 1048575 = 2^20 - 1: every element relocated during growth was copied
- for a type like `Str`, each of those copies is a heap allocation plus a `memcpy`
- libstdc++ makes the choice with `move_if_noexcept` iterators:

```sh
grep -n 'move_if_noexcept' /usr/include/c++/13/bits/stl_uninitialized.h /usr/include/c++/13/bits/stl_iterator.h | head
```

```output
/usr/include/c++/13/bits/stl_uninitialized.h:393:    __uninitialized_move_if_noexcept_a(_InputIterator __first,
/usr/include/c++/13/bits/stl_iterator.h:1823:    __make_move_if_noexcept_iterator(_Iterator __i)
/usr/include/c++/13/bits/stl_iterator.h:1832:    __make_move_if_noexcept_iterator(_Tp* __i)
```

(trimmed: four more matching lines are left out.)

---

## An empty destructor turns moves into copies

```cpp dtor.cpp
// A user-declared destructor silently removes the implicit move constructor.
#include <cstdio>
#include <vector>

struct Member {
    static inline long copies = 0, moves = 0;
    Member() = default;
    Member(const Member&) { ++copies; }
    Member(Member&&) noexcept { ++moves; }
};

struct Plain    { Member m; };                    // rule of zero: gets a move ctor
struct WithDtor { Member m; ~WithDtor() {} };     // no implicit move: copies instead

template <class T>
void run(const char* name) {
    Member::copies = Member::moves = 0;
    std::vector<T> v;
    for (int i = 0; i < 1000; ++i) v.emplace_back();
    std::printf("%-9s 1000 emplace_backs: %ld copies, %ld moves\n", name, Member::copies, Member::moves);
}

int main() {
    run<Plain>("Plain");
    run<WithDtor>("WithDtor");
}
```

```sh
g++ -std=c++20 -O2 -Wall dtor.cpp -o dtor && ./dtor
```

```output
Plain     1000 emplace_backs: 0 copies, 1023 moves
WithDtor  1000 emplace_backs: 1023 copies, 0 moves
```

- `~WithDtor() {}` suppresses the implicit move constructor, so every relocation copies `m`
- `emplace_back()` builds in place, so the only moves/copies (1023 = 1+2+...+512) are from growth

---

## The rule of zero gives noexcept for free

```cpp nothrow.cpp
// The rule of zero gives a noexcept move constructor when every member has one.
#include <memory>
#include <string>
#include <type_traits>
#include <vector>

class Buffer {
    std::string name_;
    std::vector<char> data_;
    std::unique_ptr<int> extra_;
    // no special members: rule of zero
};
static_assert(std::is_nothrow_move_constructible_v<Buffer>);

int main() {}
```

```sh
g++ -std=c++20 -O2 -Wall nothrow.cpp -o nothrow && echo "nothrow.cpp: static_assert passed"
```

```output
nothrow.cpp: static_assert passed
```

Put a `static_assert` like this next to your own types: it catches the silent-copy problem at compile time.

---

## Copy elision beats moving

```cpp elision.cpp
// Copy elision (RVO / NRVO) versus moves when returning from a function.
#include <cstdio>
#include <utility>

struct Tracer {
    Tracer() { std::puts("    default ctor"); }
    Tracer(const Tracer&) { std::puts("    copy ctor"); }
    Tracer(Tracer&&) noexcept { std::puts("    move ctor"); }
    ~Tracer() {}
};

Tracer make_prvalue() { return Tracer(); }            // RVO: guaranteed since C++17
Tracer make_named() { Tracer t; return t; }           // NRVO: allowed, GCC does it
Tracer make_moved() { Tracer t; return std::move(t); } // blocks NRVO: forces a move
Tracer make_two(bool b) {                              // two candidates: no NRVO,
    Tracer x, y;                                       // but the return is an
    if (b) return x;                                   // implicit move
    return y;
}
Tracer make_cond(bool b) {                             // ?: is not a plain name:
    Tracer x, y;                                       // no implicit move, a copy
    return b ? x : y;
}

int main() {
    std::puts("make_prvalue:"); Tracer a = make_prvalue();
    std::puts("make_named:");   Tracer b = make_named();
    std::puts("make_moved:");   Tracer c = make_moved();
    std::puts("make_two:");     Tracer d = make_two(true);
    std::puts("make_cond:");    Tracer e = make_cond(true);
}
```

---

## Elision, run

```sh
g++ -std=c++20 -O2 -Wall elision.cpp -o elision && ./elision
```

```output
elision.cpp: In function ‘Tracer make_moved()’:
elision.cpp:14:49: warning: moving a local object in a return statement prevents copy elision [-Wpessimizing-move]
   14 | Tracer make_moved() { Tracer t; return std::move(t); } // blocks NRVO: forces a move
      |                                        ~~~~~~~~~^~~
elision.cpp:14:49: note: remove ‘std::move’ call
make_prvalue:
    default ctor
make_named:
    default ctor
make_moved:
    default ctor
    move ctor
make_two:
    default ctor
    default ctor
    move ctor
make_cond:
    default ctor
    default ctor
    copy ctor
```

- `make_prvalue` (RVO, guaranteed) and `make_named` (NRVO, GCC does it): built directly in the caller, nothing else
- `return std::move(t)` blocks elision and costs a move; `-Wall` warns
- two possible locals: no elision, but `return x;` is still an **implicit move**
- `b ? x : y` is not a plain name: it **copies**

---

## Turning elision off (C++14 rules)

```sh
g++ -std=c++14 -O2 -fno-elide-constructors elision.cpp -o elision14 && ./elision14
```

```output
make_prvalue:
    default ctor
    move ctor
    move ctor
make_named:
    default ctor
    move ctor
    move ctor
make_moved:
    default ctor
    move ctor
    move ctor
make_two:
    default ctor
    default ctor
    move ctor
    move ctor
make_cond:
    default ctor
    default ctor
    copy ctor
    move ctor
```

- every function now pays two extra steps: into the return value, then into the caller's variable
- `-fno-elide-constructors` is for learning only; in C++17 the prvalue cases are elided even with it

---

## Cheat sheet

- a **copy** duplicates the resource; a **move** steals it and leaves the source empty (constant time)
- `std::move` is only a cast to `T&&`; the move constructor/assignment does the work
- `std::move` of a `const` object silently copies
- a moved-from object is **valid but unspecified**: destroy it or assign to it
- mark move operations `noexcept`, or `std::vector` copies on every reallocation
- a user-declared destructor (even empty) removes the implicit move: moves become copies
- prefer the rule of zero, and `static_assert(std::is_nothrow_move_constructible_v<T>)`
- `return local;` (elided or implicitly moved), never `return std::move(local);`
- `std::move` a named object only when you hand it off and won't use it again

Next: **cpp07**, perfect forwarding.
