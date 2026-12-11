<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ and C++20. These outputs are from:

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Also used: **gdb** (15.1), **valgrind** (3.22) and AddressSanitizer (`-fsanitize=address`, ships with g++). Most slides compile with the same flags:

```sh
CXX="g++ -std=c++20 -O2 -Wall -Wextra"
```

---

## Copies, moves, and the last owner

```cpp counts.cpp
// cpp09: shared ownership step by step. Copies add an owner, moves do not,
// and the object dies with the last owner.
#include <cstdio>
#include <memory>

struct Widget {
    int id;
    explicit Widget(int i) : id(i) { std::printf("  Widget(%d) constructed\n", id); }
    ~Widget() { std::printf("  Widget(%d) destroyed\n", id); }
};

int main() {
    std::printf("sizeof unique_ptr %zu, shared_ptr %zu, weak_ptr %zu\n",
                sizeof(std::unique_ptr<Widget>), sizeof(std::shared_ptr<Widget>),
                sizeof(std::weak_ptr<Widget>));

    auto a = std::make_shared<Widget>(1);
    std::printf("a            : use_count %ld\n", a.use_count());
    {
        auto b = a;                       // copy: one more owner
        std::printf("b = a        : use_count %ld\n", a.use_count());
        auto c = std::move(b);            // move: same owners, b is now empty
        std::printf("c = move(b)  : use_count %ld, b is %s\n", a.use_count(), b ? "set" : "null");
    }                                     // c destroyed here
    std::printf("after scope  : use_count %ld\n", a.use_count());
    std::weak_ptr<Widget> w = a;          // an observer: not an owner
    std::printf("weak w = a   : use_count %ld, expired %d\n", a.use_count(), w.expired());
    a.reset();                            // last owner gone
    std::printf("a.reset()    : expired %d, lock() is %s\n", w.expired(), w.lock() ? "set" : "null");
}
```

---

## Run it

```sh
$CXX counts.cpp -o counts && ./counts
```

```output
sizeof unique_ptr 8, shared_ptr 16, weak_ptr 16
  Widget(1) constructed
a            : use_count 1
b = a        : use_count 2
c = move(b)  : use_count 2, b is null
after scope  : use_count 1
weak w = a   : use_count 1, expired 0
  Widget(1) destroyed
a.reset()    : expired 1, lock() is null
```

- `shared_ptr` and `weak_ptr` are **two pointers** (16 bytes): the object and the control block
- a copy adds an owner; a move does not, it just empties the source
- a `weak_ptr` does not change `use_count`; after the last owner goes, it is `expired` and `lock()` gives null

---

## Inside: the control block, in gdb

```cpp inspect.cpp
// cpp09: look inside a shared_ptr and its control block with gdb.
#include <memory>

struct Widget {
    int id = 7;
};

int main() {
    auto a = std::make_shared<Widget>();
    auto b = a;
    std::weak_ptr<Widget> w = a;
    return b->id + (w.expired() ? 1 : 0);   // break here (line 12)
}
```

```sh
g++ -std=c++20 -O0 -g inspect.cpp -o inspect
gdb -q -batch -ex 'set debuginfod enabled off' -ex 'break 12' -ex run \
    -ex 'p a' -ex 'disable pretty-printer' -ex 'p a' -ex 'p *a._M_refcount._M_pi' \
    ./inspect 2>&1 | grep -E '^\$|_M_use_count|_M_weak_count'
```

```output
$1 = std::shared_ptr<Widget> (use count 2, weak count 1) = {get() = 0x55555556c2c0}
$2 = {<std::__shared_ptr<Widget, (__gnu_cxx::_Lock_policy)2>> = {<std::__shared_ptr_access<Widget, (__gnu_cxx::_Lock_policy)2, false, false>> = {<No data fields>}, _M_ptr = 0x55555556c2c0, _M_refcount = {_M_pi = 0x55555556c2b0}}, <No data fields>}
$3 = {<std::_Mutex_base<(__gnu_cxx::_Lock_policy)2>> = {<No data fields>}, _vptr._Sp_counted_base = 0x555555558cd8 <vtable for std::_Sp_counted_ptr_inplace<Widget, std::allocator<void>, (__gnu_cxx::_Lock_policy)2>+16>, _M_use_count = 2, _M_weak_count = 2}
```

- `_M_ptr` points at the `Widget`, `_M_pi` at the control block, **16 bytes** before it: `make_shared` put both in one allocation (`_Sp_counted_ptr_inplace`)
- the block has a vtable pointer and two counts: 2 owners (`a`, `b`)
- raw `_M_weak_count` is 2 for one `weak_ptr`: libstdc++ adds 1 for "any owners left", the pretty printer subtracts it

---

## Allocations: new + shared_ptr vs make_shared

```cpp alloc.cpp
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
```

---

## Run it

```sh
$CXX alloc.cpp -o alloc && ./alloc
```

```output
shared_ptr<Big>(new Big):
    operator new(1000) -> 0x5d7a177302c0
    Big()
    operator new(24) -> 0x5d7a177306b0
    ~Big()
    operator delete(0x5d7a177302c0, 1000)
    operator delete(0x5d7a177306b0, 24)
make_shared<Big>():
    operator new(1016) -> 0x5d7a177306d0
    Big()
    ~Big()
    operator delete(0x5d7a177306d0, 1016)
make_shared<Big>() with a weak_ptr that outlives it:
    operator new(1016) -> 0x5d7a177306d0
    Big()
    -- last shared_ptr goes away
    ~Big()
    -- weak_ptr goes away
    operator delete(0x5d7a177306d0, 1016)
```

- `shared_ptr(new Big)`: **two** allocations, the object (1000) and a separate 24-byte control block
- `make_shared`: **one** allocation of 1016 = 16 bytes of counts + vtable pointer, then the object
- with a surviving `weak_ptr`, `~Big()` runs when the last owner goes, but the 1016 bytes are freed only when the `weak_ptr` goes

---

## A cycle leaks; weak_ptr breaks it

```cpp cycle.cpp
// cpp09: a reference cycle leaks. Build with -DWEAK to break it with weak_ptr.
#include <cstdio>
#include <memory>
#include <string>

struct Child;

struct Parent {
    std::string name;
    std::shared_ptr<Child> child;
    explicit Parent(std::string n) : name(std::move(n)) {}
    ~Parent() { std::printf("~Parent %s\n", name.c_str()); }
};

struct Child {
    std::string name;
#ifdef WEAK
    std::weak_ptr<Parent> parent;      // observes, does not own
#else
    std::shared_ptr<Parent> parent;    // owns its parent: a cycle
#endif
    explicit Child(std::string n) : name(std::move(n)) {}
    ~Child() { std::printf("~Child %s\n", name.c_str()); }
};

int main() {
    {
        auto p = std::make_shared<Parent>("p");
        auto c = std::make_shared<Child>("c");
        p->child = c;
        c->parent = p;
        std::printf("p.use_count %ld, c.use_count %ld\n", p.use_count(), c.use_count());
#ifdef WEAK
        if (auto pp = c->parent.lock())
            std::printf("child sees parent %s\n", pp->name.c_str());
#endif
    }
    std::printf("end of scope\n");
}
```

---

## Run it, with and without the cycle

```sh
$CXX cycle.cpp -o cycle && ./cycle
valgrind --leak-check=full ./cycle 2>&1 | grep -E 'definitely lost|indirectly lost' | sed 's/^==[0-9]*== //'
```

```output
p.use_count 2, c.use_count 2
end of scope
128 (64 direct, 64 indirect) bytes in 1 blocks are definitely lost in loss record 2 of 2
   definitely lost: 64 bytes in 1 blocks
   indirectly lost: 64 bytes in 1 blocks
```

```sh
$CXX -DWEAK cycle.cpp -o cycle_weak && ./cycle_weak
valgrind --leak-check=full ./cycle_weak 2>&1 | grep -E 'All heap blocks|definitely lost' | sed 's/^==[0-9]*== //'
```

```output
p.use_count 1, c.use_count 2
child sees parent p
~Parent p
~Child c
end of scope
All heap blocks were freed -- no leaks are possible
```

- with two `shared_ptr`s, each count only drops to 1 at scope end: **no destructor runs**, valgrind finds two 64-byte blocks
- with a `weak_ptr` back-pointer, `p` has one owner, dies, and releases `c`
- `lock()` gives a temporary owner while you use the parent

---

## shared_ptr(this): two control blocks

```cpp self.cpp
// cpp09: handing out a shared_ptr to `this`.
// Default: shared_ptr<Session>(this) makes a second control block -> double delete.
// -DFIXED: enable_shared_from_this finds the existing control block.
#include <cstdio>
#include <memory>
#include <vector>

#ifdef FIXED
struct Session : std::enable_shared_from_this<Session> {
    std::shared_ptr<Session> self() { return shared_from_this(); }
#else
struct Session {
    std::shared_ptr<Session> self() { return std::shared_ptr<Session>(this); }
#endif
    ~Session() { std::printf("~Session\n"); }
};

int main() {
    std::setvbuf(stdout, nullptr, _IONBF, 0);   // print before ASan aborts
    std::vector<std::shared_ptr<Session>> pending;
    auto s = std::make_shared<Session>();
    pending.push_back(s->self());
    std::printf("s.use_count %ld, pending[0].use_count %ld\n", s.use_count(), pending[0].use_count());
}
```

---

## Run it, broken and fixed

```sh
g++ -std=c++20 -O1 -g -fsanitize=address self.cpp -o self && ./self 2>&1 | grep -E '^s\.|~Session|ERROR|SUMMARY'
```

```output
s.use_count 1, pending[0].use_count 1
~Session
~Session
==4459==ERROR: AddressSanitizer: attempting free on address which was not malloc()-ed: 0x503000000050 in thread T0
SUMMARY: AddressSanitizer: bad-free ../../../../src/libsanitizer/asan/asan_new_delete.cpp:164 in operator delete(void*, unsigned long)
```

```sh
g++ -std=c++20 -O1 -g -fsanitize=address -DFIXED self.cpp -o self_fixed && ./self_fixed
```

```output
s.use_count 2, pending[0].use_count 2
~Session
```

- `shared_ptr(this)` starts a **second** control block: both count 1, both destroy the object
- the second one calls `delete` on a pointer into the `make_shared` block, which was never `new`ed alone: ASan's `bad-free`
- `enable_shared_from_this` remembers the first block, so `shared_from_this()` shares it: count 2, one destructor

---

## The cost of a copy

```cpp refcost.cpp
// cpp09: what a shared_ptr copy costs. libstdc++ skips the atomic
// instructions while the process is single-threaded (__libc_single_threaded),
// so we time the same loop before and after starting one thread.
#include <chrono>
#include <cstdio>
#include <memory>
#include <sys/single_threaded.h>
#include <thread>

__attribute__((noipa)) int use(std::shared_ptr<int> p) { return *p; }        // by value: copy
__attribute__((noipa)) int use_ref(const std::shared_ptr<int>& p) { return *p; }  // by reference

template <class F>
static double ns_per_call(F f) {
    constexpr int N = 20'000'000;
    long sum = 0;
    auto t0 = std::chrono::steady_clock::now();
    for (int i = 0; i < N; ++i) sum += f();
    auto t1 = std::chrono::steady_clock::now();
    if (sum == 42) std::puts("");   // keep sum alive
    return std::chrono::duration<double, std::nano>(t1 - t0).count() / N;
}

int main() {
    auto p = std::make_shared<int>(1);
    std::printf("__libc_single_threaded = %d\n", (int)__libc_single_threaded);
    std::printf("  by value     : %5.2f ns/call\n", ns_per_call([&] { return use(p); }));
    std::printf("  by const ref : %5.2f ns/call\n", ns_per_call([&] { return use_ref(p); }));
    std::thread([] {}).join();          // the process is now multi-threaded, for good
    std::printf("__libc_single_threaded = %d\n", (int)__libc_single_threaded);
    std::printf("  by value     : %5.2f ns/call\n", ns_per_call([&] { return use(p); }));
    std::printf("  by const ref : %5.2f ns/call\n", ns_per_call([&] { return use_ref(p); }));
}
```

---

## Run it (twice)

```sh
$CXX refcost.cpp -o refcost && ./refcost && ./refcost
```

```output
__libc_single_threaded = 1
  by value     :  4.84 ns/call
  by const ref :  1.21 ns/call
__libc_single_threaded = 0
  by value     :  9.60 ns/call
  by const ref :  1.53 ns/call
__libc_single_threaded = 1
  by value     :  5.40 ns/call
  by const ref :  1.25 ns/call
__libc_single_threaded = 0
  by value     :  9.71 ns/call
  by const ref :  1.16 ns/call
```

- timings are noisy and machine-dependent (these are from one WSL run); compare the ratios
- by value costs an increment and a decrement; once a thread has started they are **atomic**, and the copy roughly doubles in cost
- by `const&` there is no count change at all

---

## The generated code for one copy

```cpp copy.cpp
// cpp09: the code GCC generates for one shared_ptr copy.
#include <memory>

std::shared_ptr<int> copy(const std::shared_ptr<int>& p) {
    return p;
}
```

```sh
g++ -std=c++20 -O2 -S -masm=intel -fno-asynchronous-unwind-tables -fcf-protection=none copy.cpp -o - \
    | sed -n '/^_Z4copyRKSt10shared_ptrIiE:/,/\.size/p' | grep -vE '^\s*\.(p2align|size)'
```

```output
_Z4copyRKSt10shared_ptrIiE:
.LFB3348:
	.cfi_startproc
	movdqu	xmm0, XMMWORD PTR [rsi]
	mov	rax, rdi
	movups	XMMWORD PTR [rdi], xmm0
	mov	rdx, QWORD PTR 8[rdi]
	test	rdx, rdx
	je	.L1
	cmp	BYTE PTR __libc_single_threaded[rip], 0
	je	.L3
	add	DWORD PTR 8[rdx], 1
	ret
.L3:
	lock add	DWORD PTR 8[rdx], 1
.L1:
	ret
	.cfi_endproc
.LFE3348:
```

- copy both pointers (16 bytes, one `movdqu`/`movups`), then, if there is a control block, bump the count at offset 8
- `__libc_single_threaded` set: a plain `add`; otherwise `lock add`, the atomic increment

---

## Cheat sheet

- `shared_ptr` = two pointers: the object and a control block holding use count, weak count, deleter
- a copy adds an owner (atomic increment once threads exist); a move does not
- the object dies with the last `shared_ptr`; the control block dies with the last `weak_ptr`
- prefer `make_shared`: one allocation instead of two (but weak_ptrs then keep the object's memory)
- two `shared_ptr`s pointing at each other leak; make the back-pointer a `weak_ptr`, use `lock()` to access
- never `shared_ptr<T>(this)`: inherit `enable_shared_from_this` and call `shared_from_this()`
- pass `const shared_ptr&` or `T&` when not taking shared ownership; by value only when you keep a copy
- prefer `unique_ptr` when there is one owner

Next: **cpp10**, writing your own owning type.
