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

Also used: **gdb** (15.1) for one slide, **strace** (6.8) for one, and AddressSanitizer (`-fsanitize=address`, ships with g++). Most slides compile with the same flags:

```sh
CXX="g++ -std=c++20 -O2 -Wall -Wextra"
```

---

## The problem: a raw owning pointer leaks

```cpp leak.cpp
// The problem: a raw owning pointer leaks on every early exit.
// Build with -DFIXED to see the unique_ptr version.
#include <cstdio>
#include <memory>
#include <stdexcept>

struct Res {
    Res() { std::puts("  Res built"); }
    ~Res() { std::puts("  Res destroyed"); }
};

void may_throw(bool b) {
    if (b) throw std::runtime_error("boom");
}

#ifndef FIXED
void work(bool fail) {
    Res* r = new Res;
    may_throw(fail);        // throws: the delete below never runs
    delete r;
}
#else
void work(bool fail) {
    auto r = std::make_unique<Res>();
    may_throw(fail);        // throws: ~unique_ptr runs during unwinding
}
#endif

int main() {
    std::puts("work(false):");
    work(false);
    std::puts("work(true):");
    try {
        work(true);
    } catch (const std::exception& e) {
        std::printf("  caught: %s\n", e.what());
    }
}
```

---

## Run it, raw and fixed

```sh
$CXX leak.cpp -o leak && ./leak
```

```output
work(false):
  Res built
  Res destroyed
work(true):
  Res built
  caught: boom
```

```sh
$CXX -DFIXED leak.cpp -o leak_fixed && ./leak_fixed
```

```output
work(false):
  Res built
  Res destroyed
work(true):
  Res built
  Res destroyed
  caught: boom
```

- raw pointer: when `may_throw` throws, `delete r` is skipped and `Res` is **never destroyed**
- `unique_ptr`: its destructor runs during stack unwinding, before the `catch`

---

## Ownership transfer

```cpp transfer.cpp
// Ownership transfer with std::unique_ptr (libstdc++ 13, GCC 13.3).
#include <cstdio>
#include <memory>
#include <type_traits>
#include <utility>

struct Res {
    int id;
    explicit Res(int i) : id(i) { std::printf("  Res(%d) built at %p\n", id, static_cast<void*>(this)); }
    ~Res() { std::printf("  Res(%d) destroyed\n", id); }
};

static_assert(!std::is_copy_constructible_v<std::unique_ptr<Res>>);
static_assert(std::is_nothrow_move_constructible_v<std::unique_ptr<Res>>);

std::unique_ptr<Res> make(int id) { return std::make_unique<Res>(id); }

void sink(std::unique_ptr<Res> p) {          // takes ownership
    std::printf("  sink owns Res(%d)\n", p->id);
}                                            // destroyed here

void peek(const Res& r) {                    // only borrows
    std::printf("  peek sees Res(%d)\n", r.id);
}

int main() {
    auto a = make(1);
    std::printf("a.get()=%p\n", static_cast<void*>(a.get()));
    std::unique_ptr<Res> b = std::move(a);
    std::printf("after move: a.get()=%p  b.get()=%p\n", static_cast<void*>(a.get()),
                static_cast<void*>(b.get()));
#ifdef TRY_COPY
    std::unique_ptr<Res> c = b;
#endif
    peek(*b);
    sink(std::move(b));
    std::printf("after sink: b is %s\n", b ? "set" : "null");

    auto d = make(2);
    d = make(3);                             // move assignment destroys Res(2)
    std::puts("reset:");
    d.reset();                               // destroys Res(3)

    auto e = make(4);
    Res* raw = e.release();                  // gives up ownership, deletes nothing
    std::printf("after release: e is %s, raw->id=%d\n", e ? "set" : "null", raw->id);
    delete raw;                              // now it is our job
    std::puts("end of main");
}
```

---

## Run it

```sh
$CXX transfer.cpp -o transfer && ./transfer
```

```output
  Res(1) built at 0x6474d92fc2b0
a.get()=0x6474d92fc2b0
after move: a.get()=(nil)  b.get()=0x6474d92fc2b0
  peek sees Res(1)
  sink owns Res(1)
  Res(1) destroyed
after sink: b is null
  Res(2) built at 0x6474d92fc2b0
  Res(3) built at 0x6474d92fd2e0
  Res(2) destroyed
reset:
  Res(3) destroyed
  Res(4) built at 0x6474d92fd2e0
after release: e is null, raw->id=4
  Res(4) destroyed
end of main
```

- a move copies the pointer and sets the source to **null**; the object does not move (same address)
- `sink` takes the `unique_ptr` by value, so `Res(1)` dies when `sink` returns
- move-assigning `d = make(3)` destroys the old `Res(2)` first; `reset()` destroys `Res(3)`
- `release()` hands back the raw pointer and deletes nothing: the `delete` is yours now

(Addresses differ on every run.)

---

## Copying is a compile error

```sh
$CXX -DTRY_COPY transfer.cpp -o transfer_err 2>&1 | grep -E 'error|note' | head -4
```

```output
transfer.cpp:33:30: error: use of deleted function ‘std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&) [with _Tp = Res; _Dp = std::default_delete<Res>]’
/usr/include/c++/13/bits/unique_ptr.h:522:7: note: declared here
```

The copy constructor is `= delete`d. Ownership can only be **moved**, so there is never more than one owner.

---

## What the deleter costs: sizeof

```cpp sizes.cpp
// sizeof tricks: what the deleter costs. libstdc++ 13, x86-64.
#include <cstdio>
#include <functional>
#include <memory>
#include <tuple>
#include <utility>

struct Empty { void operator()(int* p) const noexcept { delete p; } };
struct FinalEmpty final { void operator()(int* p) const noexcept { delete p; } };
struct WithState { int flags; void operator()(int* p) const noexcept { delete p; } };

void free_fn(int* p) { delete p; }

struct PairEmpty { int* p; Empty e; };                       // empty member takes a byte, then padding
struct NoUniq { int* p; [[no_unique_address]] Empty e; };    // the attribute libstdc++ uses

#define SZ(...) std::printf("%-46s %2zu\n", #__VA_ARGS__, sizeof(__VA_ARGS__))

int main() {
    auto stateless = [](int* p) { delete p; };
    long a = 1, b = 2;
    auto cap1 = [a](int* p) { (void)a; delete p; };
    auto cap2 = [a, b](int* p) { (void)a; (void)b; delete p; };

    SZ(int*);
    SZ(Empty);
    SZ(std::unique_ptr<int>);
    SZ(std::unique_ptr<int, Empty>);
    SZ(std::unique_ptr<int, decltype(stateless)>);
    SZ(std::unique_ptr<int, WithState>);
    SZ(std::unique_ptr<int, void (*)(int*)>);
    SZ(std::unique_ptr<int, decltype(cap1)>);
    SZ(std::unique_ptr<int, decltype(cap2)>);
    SZ(std::unique_ptr<int, std::function<void(int*)>>);
    SZ(std::unique_ptr<int, FinalEmpty>);
    SZ(std::unique_ptr<int[]>);
    SZ(std::pair<int*, Empty>);
    SZ(std::tuple<int*, Empty>);
    SZ(PairEmpty);
    SZ(NoUniq);
    SZ(std::shared_ptr<int>);
    (void)free_fn;
}
```

---

## Run it

```sh
$CXX sizes.cpp -o sizes && ./sizes
```

```output
int*                                            8
Empty                                           1
std::unique_ptr<int>                            8
std::unique_ptr<int, Empty>                     8
std::unique_ptr<int, decltype(stateless)>       8
std::unique_ptr<int, WithState>                16
std::unique_ptr<int, void (*)(int*)>           16
std::unique_ptr<int, decltype(cap1)>           16
std::unique_ptr<int, decltype(cap2)>           24
std::unique_ptr<int, std::function<void(int*)>> 40
std::unique_ptr<int, FinalEmpty>               16
std::unique_ptr<int[]>                          8
std::pair<int*, Empty>                         16
std::tuple<int*, Empty>                         8
PairEmpty                                      16
NoUniq                                          8
std::shared_ptr<int>                           16
```

- an **empty** deleter (default, empty struct, capture-less lambda) costs nothing: 8 bytes, same as `int*`
- a function pointer, any state, or a capturing lambda is stored next to the pointer: 16, 24, or 40 for `std::function`
- `final` blocks the empty-base trick in libstdc++'s `tuple`, so `FinalEmpty` makes it 16
- a plain empty member still takes a byte plus padding (`PairEmpty` 16); `[[no_unique_address]]` removes it (`NoUniq` 8)

---

## Inside it, in gdb

```cpp inspect.cpp
// A unique_ptr to look at in gdb: what is really inside it?
#include <memory>

struct Del { void operator()(int* p) const noexcept { delete p; } };

int main() {
    std::unique_ptr<int> up(new int(42));
    std::unique_ptr<int, Del> ud(new int(7));
    std::unique_ptr<int, void (*)(int*)> uf(new int(9), [](int* p) { delete p; });
    return *up + *ud + *uf;     // breakpoint here
}
```

```sh
g++ -std=c++20 -O0 -g inspect.cpp -o inspect
gdb -q -batch -ex 'set debuginfod enabled off' -ex 'break 10' -ex run -ex 'disable pretty-printer' \
    -ex 'p up' -ex 'p ud' -ex 'p uf' ./inspect 2>&1 | grep '^\$'
```

```output
$1 = {_M_t = {<std::__uniq_ptr_impl<int, std::default_delete<int> >> = {_M_t = {<std::_Tuple_impl<0, int*, std::default_delete<int> >> = {<std::_Tuple_impl<1, std::default_delete<int> >> = {<std::_Head_base<1, std::default_delete<int>, true>> = {_M_head_impl = {<No data fields>}}, <No data fields>}, <std::_Head_base<0, int*, false>> = {_M_head_impl = 0x55555556b2b0}, <No data fields>}, <No data fields>}}, <No data fields>}}
$2 = {_M_t = {<std::__uniq_ptr_impl<int, Del>> = {_M_t = {<std::_Tuple_impl<0, int*, Del>> = {<std::_Tuple_impl<1, Del>> = {<std::_Head_base<1, Del, true>> = {_M_head_impl = {<No data fields>}}, <No data fields>}, <std::_Head_base<0, int*, false>> = {_M_head_impl = 0x55555556b2d0}, <No data fields>}, <No data fields>}}, <No data fields>}}
$3 = {_M_t = {<std::__uniq_ptr_impl<int, void (*)(int*)>> = {_M_t = {<std::_Tuple_impl<0, int*, void (*)(int*)>> = {<std::_Tuple_impl<1, void (*)(int*)>> = {<std::_Head_base<1, void (*)(int*), false>> = {_M_head_impl = 0x5555555551d3 <_FUN(int*)>}, <No data fields>}, <std::_Head_base<0, int*, false>> = {_M_head_impl = 0x55555556b2f0}, <No data fields>}, <No data fields>}}, <No data fields>}}
```

- layers: `unique_ptr` → `__uniq_ptr_impl` → `std::tuple<int*, Deleter>`
- an empty deleter sits in a `_Head_base<..., true>` with **no data fields** (empty base optimization)
- the function pointer deleter is a real field (`false`) holding the lambda's address `_FUN`

---

## Three kinds of deleter

```cpp deleters.cpp
// Three kinds of deleter, and when each one runs.
#include <cstdio>
#include <memory>

void fn_deleter(int* p) { std::printf("  function deleter(%d)\n", *p); delete p; }

struct Functor {
    const char* tag;
    void operator()(int* p) const { std::printf("  functor deleter [%s](%d)\n", tag, *p); delete p; }
};

int main() {
    {
        std::puts("function pointer:");
        std::unique_ptr<int, void (*)(int*)> p(new int(1), fn_deleter);   // pointer stored in the object
    }
    {
        std::puts("lambda:");
        auto del = [](int* p) { std::printf("  lambda deleter(%d)\n", *p); delete p; };
        std::unique_ptr<int, decltype(del)> p(new int(2), del);
    }
    {
        std::puts("stateful functor:");
        std::unique_ptr<int, Functor> p(new int(3), Functor{"from main"});
        std::printf("  get_deleter().tag = %s\n", p.get_deleter().tag);
    }
    {
        std::puts("empty unique_ptr, deleter not called:");
        std::unique_ptr<int, Functor> p(nullptr, Functor{"never"});
    }
    {
        std::puts("reset(new) calls the deleter on the old pointer:");
        std::unique_ptr<int, Functor> p(new int(4), Functor{"A"});
        p.reset(new int(5));
        std::puts("  reset returned");
    }
    std::puts("done");
}
```

---

## Run it

```sh
$CXX deleters.cpp -o deleters && ./deleters
```

```output
function pointer:
  function deleter(1)
lambda:
  lambda deleter(2)
stateful functor:
  get_deleter().tag = from main
  functor deleter [from main](3)
empty unique_ptr, deleter not called:
reset(new) calls the deleter on the old pointer:
  functor deleter [A](4)
  reset returned
  functor deleter [A](5)
done
```

- each deleter runs once, when its `unique_ptr` leaves scope
- `get_deleter()` gives access to a stateful deleter's data
- a null `unique_ptr` **never** calls its deleter
- `reset(new)` deletes the old object immediately, the new one at scope end

---

## Wrapping a C resource: FILE*

```cpp file.cpp
// Wrapping a C resource: FILE* owned by a unique_ptr with a custom deleter.
#include <cstdio>
#include <memory>
#include <utility>

struct FileCloser {
    void operator()(std::FILE* f) const noexcept {
        std::puts("  FileCloser: fclose");
        std::fclose(f);
    }
};
using File = std::unique_ptr<std::FILE, FileCloser>;

File open_file(const char* path, const char* mode) {
    return File(std::fopen(path, mode));         // null on failure: the deleter is skipped
}

long count_bytes(std::FILE* f) {                 // borrows the raw handle
    long n = 0;
    while (std::fgetc(f) != EOF) ++n;
    return n;
}

int main() {
    File f = open_file("/etc/hostname", "r");
    if (!f) { std::puts("open failed"); return 1; }
    std::printf("bytes in /etc/hostname: %ld\n", count_bytes(f.get()));

    File g = std::move(f);                       // the handle moves, nothing is closed
    std::printf("f is %s, g is %s\n", f ? "open" : "empty", g ? "open" : "empty");

    File missing = open_file("/no/such/file", "r");
    std::printf("missing is %s\n", missing ? "open" : "empty");   // dtor does not call fclose(nullptr)

    std::puts("leaving main:");
}
```

---

## Run it, then watch the syscalls

```sh
$CXX file.cpp -o file && ./file
strace -e trace=openat,close ./file 2>&1 >/dev/null | sed -n '/hostname/,$p'
```

```output
bytes in /etc/hostname: 14
f is empty, g is open
missing is empty
leaving main:
  FileCloser: fclose
openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 3
openat(AT_FDCWD, "/no/such/file", O_RDONLY) = -1 ENOENT (No such file or directory)
close(3)                                = 0
+++ exited with 0 +++
```

- the byte count is your machine's host name length plus a newline
- moving `f` into `g` closes nothing; the failed open gives a null `File`, so no `fclose(nullptr)`
- strace confirms: two opens, exactly **one** `close(3)`

---

## Hierarchies and arrays

```cpp hier.cpp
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
```

```sh
$CXX hier.cpp -o hier && ./hier
$CXX -DVIRTUAL hier.cpp -o hier_virtual && ./hier_virtual
```

```output
unique_ptr<Base> holding a Derived:
  d is null, b is set
  ~Base
array form:
  arr[0]=0 arr[2]=7
unique_ptr<Base> holding a Derived:
  d is null, b is set
  ~Derived
  ~Base
array form:
  arr[0]=0 arr[2]=7
```

- without a `virtual` destructor, only `~Base` runs (undefined behaviour)
- with it, `~Derived` then `~Base`
- `make_unique<int[]>(4)` zero-initializes and its deleter uses `delete[]`

---

## Mistakes, caught at run time by ASan

```cpp mistakes.cpp
// Classic unique_ptr mistakes; each one is switched on by a -D flag.
#include <cstdio>
#include <memory>

#if defined(DOUBLE)
int main() {
    int* raw = new int(1);
    std::unique_ptr<int> a(raw);
    std::unique_ptr<int> b(raw);        // second owner of the same object
    std::puts("two owners built");
}                                       // both destructors delete raw
#elif defined(MISMATCH)
int main() {
    std::unique_ptr<int> p(new int[3]); // wrong form: delete, not delete[]
    std::puts("array owned by the single-object form");
}
#elif defined(GETDELETE)
int main() {
    auto p = std::make_unique<int>(5);
    delete p.get();                     // get() does not give up ownership
    std::puts("deleted through get()");
}
#elif defined(EXPLICIT)
int main() {
    std::unique_ptr<int> p = new int(2);    // the constructor from a raw pointer is explicit
}
#elif defined(INCOMPLETE)
struct Impl;                            // declared, never defined here
struct Widget {
    std::unique_ptr<Impl> impl;
};
int main() {
    Widget w;                           // implicit ~Widget needs ~unique_ptr<Impl>
}
#endif
```

---

## The mistakes, reported

```sh
for d in DOUBLE MISMATCH GETDELETE; do
    g++ -std=c++20 -O1 -g -fsanitize=address -D$d mistakes.cpp -o mistakes && ./mistakes 2>&1 | grep -E 'ERROR|SUMMARY'
done
```

```output
==114143==ERROR: AddressSanitizer: attempting double-free on 0x502000000010 in thread T0:
SUMMARY: AddressSanitizer: double-free ../../../../src/libsanitizer/asan/asan_new_delete.cpp:164 in operator delete(void*, unsigned long)
==114150==ERROR: AddressSanitizer: alloc-dealloc-mismatch (operator new [] vs operator delete) on 0x502000000010
SUMMARY: AddressSanitizer: alloc-dealloc-mismatch ../../../../src/libsanitizer/asan/asan_new_delete.cpp:164 in operator delete(void*, unsigned long)
==114163==ERROR: AddressSanitizer: attempting double-free on 0x502000000010 in thread T0:
SUMMARY: AddressSanitizer: double-free ../../../../src/libsanitizer/asan/asan_new_delete.cpp:164 in operator delete(void*, unsigned long)
```

And two the compiler catches:

```sh
g++ -std=c++20 -DEXPLICIT mistakes.cpp -o mistakes_err 2>&1 | grep -E 'error' | head -2
g++ -std=c++20 -DINCOMPLETE mistakes.cpp -o mistakes_err 2>&1 | grep -E 'error|required from here'
```

```output
mistakes.cpp:25:30: error: conversion from ‘int*’ to non-scalar type ‘std::unique_ptr<int>’ requested
mistakes.cpp:29:8:   required from here
/usr/include/c++/13/bits/unique_ptr.h:97:23: error: invalid application of ‘sizeof’ to incomplete type ‘Impl’
```

- two owners of one raw pointer, or `delete p.get()`: **double free**
- `unique_ptr<int>` holding `new int[3]`: `delete` instead of `delete[]`; use `unique_ptr<int[]>`
- `= new int(2)` does not compile: the raw-pointer constructor is `explicit`
- pimpl: `~unique_ptr<Impl>` needs the full type; declare `~Widget()` in the header, define it where `Impl` is complete

---

## Is it free? The caller's code

```cpp abi.cpp
// Is unique_ptr free? Compare what the caller does with a raw pointer and with a
// unique_ptr passed by value. take_* are defined in another file, so the call stays.
#include <memory>

void take_raw(int* p);
void take_up(std::unique_ptr<int> p);

void call_raw(int* p) { take_raw(p); }
void call_up(std::unique_ptr<int> p) { take_up(std::move(p)); }
```

```sh
g++ -std=c++20 -O2 -fcf-protection=none -fno-stack-protector -fno-asynchronous-unwind-tables -S -o - abi.cpp \
    | sed -n '/^_Z8call_rawPi:/,/^\t\.size\t_Z8call_rawPi/p;/^_Z7call_upSt10unique_ptrIiSt14default_deleteIiEE:/,/^\tret/p' \
    | grep -E '^_Z|^\s+(jmp|pushq|subq|movq|movl|leaq|call|testq|je|addq|popq|ret)'
```

```output
_Z8call_rawPi:
	jmp	_Z8take_rawPi@PLT
_Z7call_upSt10unique_ptrIiSt14default_deleteIiEE:
	pushq	%rbx
	subq	$16, %rsp
	movq	(%rdi), %rax
	movq	$0, (%rdi)
	leaq	8(%rsp), %rdi
	movq	%rax, 8(%rsp)
	call	_Z7take_upSt10unique_ptrIiSt14default_deleteIiEE@PLT
	movq	8(%rsp), %rdi
	testq	%rdi, %rdi
	je	.L3
	movl	$4, %esi
	call	_ZdlPvm@PLT
	addq	$16, %rsp
	popq	%rbx
	ret
```

- the raw pointer: one `jmp`, a tail call
- `unique_ptr` has a non-trivial destructor, so the ABI passes it **in memory**, not in a register
- the caller builds a temporary, nulls the source (`movq $0`), and after the call checks and deletes whatever is left
- the deleter cost is zero; the parameter-passing cost is real (pass `T*` or `T&` when not transferring ownership)

---

## Cheat sheet

- `std::unique_ptr<T>` = exactly one owner; it deletes the object when it is destroyed, on every path
- create with `std::make_unique<T>(args...)`; never give one raw pointer to two owners
- move-only: `std::move` transfers ownership and leaves the source null
- `reset()` deletes now, `release()` gives up ownership without deleting, `get()` only borrows
- empty deleters are free (8 bytes); function pointers and state add to the size
- custom deleters wrap C resources (`FILE*`, handles); a null pointer never reaches the deleter
- deleting through a base pointer needs a `virtual` destructor; arrays need `unique_ptr<T[]>`
- parameters: `unique_ptr<T>` by value to take ownership, `T&`/`T*` to borrow

Next: **cpp09**, shared_ptr and weak_ptr.
