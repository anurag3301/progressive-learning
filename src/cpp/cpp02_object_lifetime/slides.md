<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ (any version with C++20; these outputs are from **g++ 13.3** on Ubuntu 24.04) and, for one slide, `valgrind`.

Every program includes this tiny helper. Save it as `tracer.h` in one folder, and put each `.cpp` from the next slides next to it.

```cpp tracer.h
#pragma once
#include <cstdio>

// Logs every constructor and destructor call with the object's name.
struct Tracer {
    const char* name;
    explicit Tracer(const char* n) : name(n) { std::printf("  ctor %s\n", name); }
    ~Tracer() { std::printf("  dtor %s\n", name); }
};
```

---

## Four storage durations, one program

One `Tracer` in each kind of storage the language has.

```cpp storage.cpp
#include "tracer.h"
#include <thread>

Tracer global("global");                 // static storage, namespace scope

void f() {
    static Tracer local("static local"); // static storage, built on first call
    std::printf("  f() runs\n");
}

thread_local Tracer tl("thread_local");  // one per thread

int main() {
    std::printf("main starts\n");
    {
        Tracer a("a");                   // automatic storage
        Tracer b("b");
        std::printf("  leaving scope\n");
    }
    f();
    f();
    Tracer* p = new Tracer("heap");      // dynamic storage
    delete p;
    std::thread t([] { std::printf("  thread uses %s\n", tl.name); });
    t.join();
    std::printf("main returns\n");
}
```

---

## Run it

```sh
g++ -std=c++20 -O0 storage.cpp -o storage
./storage
```

```output
  ctor global
main starts
  ctor a
  ctor b
  leaving scope
  dtor b
  dtor a
  ctor static local
  f() runs
  f() runs
  ctor heap
  dtor heap
  ctor thread_local
  thread uses thread_local
  dtor thread_local
main returns
  dtor static local
  dtor global
```

- **automatic** `a`, `b`: built in order, destroyed in reverse when the block ends
- **static** `global`: built before `main`, destroyed after it returns
- **static local**: built on the first call to `f()` only, destroyed after `main`, before `global`
- **thread_local**: built and destroyed inside the thread that used it
- **dynamic** `heap`: lives exactly from `new` to `delete`

---

## Where they sit in the binary

```sh
nm -C storage | grep -E "Tracer|guard|tl$|global$|local$"
```

```output
0000000000001a53 t _GLOBAL__sub_I_global
0000000000004030 b guard variable for f()::local
0000000000001a62 W Tracer::Tracer(char const*)
0000000000001a62 W Tracer::Tracer(char const*)
0000000000001aa2 W Tracer::~Tracer()
0000000000001aa2 W Tracer::~Tracer()
00000000000018c2 T TLS init function for tl
0000000000001b9c t TLS wrapper function for tl
0000000000004028 b f()::local
                 U __cxa_guard_abort@CXXABI_1.3
                 U __cxa_guard_acquire@CXXABI_1.3
                 U __cxa_guard_release@CXXABI_1.3
0000000000000008 b __tls_guard
0000000000004020 B global
0000000000000000 B tl
```

- `global` and `f()::local` are in **.bss** (`b`/`B`), plus a **guard variable** that records whether `local` is built yet
- `_GLOBAL__sub_I_global` is the startup code that constructs `global` before `main`
- `tl` is in the **TLS** segment, reached through a TLS wrapper and init function
- automatic and dynamic objects have **no symbol**: they live in a stack frame or wherever `operator new` found memory

---

## thread_local: one copy per thread

```cpp threads.cpp
#include "tracer.h"
#include <thread>

thread_local Tracer tl("tl");
thread_local int counter = 0;

void work(const char* who) {
    for (int i = 0; i < 3; ++i) ++counter;
    std::printf("  %s: counter = %d\n", who, counter);
}

int main() {
    std::printf("main starts\n");
    work("main");
    std::thread t1([] { std::printf("  t1 sees %s\n", tl.name); work("t1"); });
    t1.join();
    std::thread t2([] { work("t2"); });   // never touches tl
    t2.join();
    std::printf("  main sees %s\n", tl.name);
    std::printf("main returns\n");
}
```

```sh
g++ -std=c++20 -O0 threads.cpp -o threads
./threads
```

```output
main starts
  main: counter = 3
  ctor tl
  t1 sees tl
  t1: counter = 3
  dtor tl
  t2: counter = 3
  ctor tl
  main sees tl
main returns
  dtor tl
```

- every thread's `counter` starts at 0, so all three print 3
- `t2` never uses `tl`, so its copy is **never constructed**
- main's copy is built lazily on first use (`main sees tl`) and destroyed when main's thread ends

---

## std::exit skips local destructors

```cpp exitorder.cpp
#include "tracer.h"
#include <cstdlib>

Tracer g1("g1");
Tracer g2("g2");

Tracer& late() { static Tracer s("late static"); return s; }

int main() {
    std::printf("main starts\n");
    late();
    Tracer a("automatic a");
    std::printf("calling std::exit(0)\n");
    std::exit(0);      // automatic objects are NOT destroyed
}
```

```sh
g++ -std=c++20 -O0 exitorder.cpp -o exitorder
./exitorder
```

```output
  ctor g1
  ctor g2
main starts
  ctor late static
  ctor automatic a
calling std::exit(0)
  dtor late static
  dtor g2
  dtor g1
```

- statics die in **reverse order of construction**: `late static`, `g2`, `g1`
- there is **no** `dtor automatic a`: `std::exit` does not unwind the stack
- `return` from main would destroy `a` first; `std::abort()` runs no destructors at all

---

## A real leak, found by valgrind

```cpp leak.cpp
#include "tracer.h"

int main() {
    Tracer* p = new Tracer("leaked");
    Tracer* q = new Tracer("freed");
    delete q;
    (void)p;   // forgot delete p
}
```

```sh
g++ -std=c++20 -g -O0 leak.cpp -o leak
./leak
```

```output
  ctor leaked
  ctor freed
  dtor freed
```

No error, just a missing `dtor leaked`. Now under valgrind (`-g` gives it line numbers):

```sh
valgrind --leak-check=full ./leak
```

```output
==1022== HEAP SUMMARY:
==1022==     in use at exit: 8 bytes in 1 blocks
==1022==   total heap usage: 4 allocs, 3 frees, 77,840 bytes allocated
==1022== 
==1022== 8 bytes in 1 blocks are definitely lost in loss record 1 of 1
==1022==    at 0x4846FA3: operator new(unsigned long) (in /usr/libexec/valgrind/vgpreload_memcheck-amd64-linux.so)
==1022==    by 0x1091C3: main (leak.cpp:4)
==1022== 
==1022== LEAK SUMMARY:
==1022==    definitely lost: 8 bytes in 1 blocks
```

(trimmed: the banner and the program's own lines are left out.) 8 bytes, because a `Tracer` is one pointer; `leak.cpp:4` is the `new` that was never deleted. The fix in real code: let `std::unique_ptr` own it.

---

## Bases and members: built in declaration order

```cpp members.cpp
#include "tracer.h"

struct Base {
    Tracer t{"Base"};
};

struct Widget : Base {
    Tracer y{"member y"};   // declared first
    Tracer x{"member x"};
    // initializer list written in a different order: ignored for ordering
    Widget() : x("member x"), y("member y") { std::printf("  Widget body\n"); }
    ~Widget() { std::printf("  ~Widget body\n"); }
};

int main() {
    Widget w;
    std::printf("--- end of main\n");
}
```

```sh
g++ -std=c++20 -Wall members.cpp -o members
./members
```

```output
  ctor Base
  ctor member y
  ctor member x
  Widget body
--- end of main
  ~Widget body
  dtor member x
  dtor member y
  dtor Base
```

- construction: **base**, then **members in declaration order**, then the constructor **body**
- destruction is the exact mirror
- the initializer list says `x` first, but `y` is built first: declaration order always wins

---

## -Wall warns about the reordered list

The compile on the previous slide printed this:

```output
members.cpp: In constructor ‘Widget::Widget()’:
members.cpp:9:12: warning: ‘Widget::x’ will be initialized after [-Wreorder]
    9 |     Tracer x{"member x"};
      |            ^
members.cpp:8:12: warning:   ‘Tracer Widget::y’ [-Wreorder]
    8 |     Tracer y{"member y"};   // declared first
      |            ^
members.cpp:11:5: warning:   when initialized here [-Wreorder]
   11 |     Widget() : x("member x"), y("member y") { std::printf("  Widget body\n"); }
      |     ^~~~~~
```

It matters when one member's initializer reads another member that is not built yet. Habit: write initializers in declaration order.

---

## Temporaries die at the semicolon (unless extended)

```cpp temps.cpp
#include "tracer.h"

Tracer make(const char* n) { return Tracer(n); }

int main() {
    std::printf("1: plain temporary\n");
    make("temp");
    std::printf("1: next statement\n");

    std::printf("2: bound to const&\n");
    const Tracer& r = make("extended");
    std::printf("2: still alive: %s\n", r.name);

    std::printf("3: end of main\n");
}
```

```sh
g++ -std=c++20 -O0 temps.cpp -o temps
./temps
```

```output
1: plain temporary
  ctor temp
  dtor temp
1: next statement
2: bound to const&
  ctor extended
2: still alive: extended
3: end of main
  dtor extended
```

- case 1: one ctor, one dtor, before the next statement (C++17 copies nothing on return)
- case 2: binding to a `const&` **extends** the temporary's life to the reference's scope

---

## Extension does not pass through a function

```cpp dangle.cpp
#include "tracer.h"

Tracer make(const char* n) { return Tracer(n); }
const Tracer& pass(const Tracer& t) { return t; }

const Tracer& bad() {
    Tracer t("local");
    return t;          // reference to a dead object
}

int main() {
    std::printf("A: extension does not pass through a function\n");
    const Tracer& r = pass(make("temp"));
    std::printf("A: r is now dangling\n");
    (void)r;
}
```

```sh
g++ -std=c++20 -Wall -O0 dangle.cpp -o dangle
./dangle
```

```output
dangle.cpp: In function ‘const Tracer& bad()’:
dangle.cpp:8:12: warning: reference to local variable ‘t’ returned [-Wreturn-local-addr]
    8 |     return t;          // reference to a dead object
      |            ^
dangle.cpp:7:12: note: declared here
    7 |     Tracer t("local");
      |            ^
A: extension does not pass through a function
  ctor temp
  dtor temp
A: r is now dangling
```

- through `pass()`, `temp` dies at the semicolon and `r` dangles; **no warning** for this one
- `bad()` returning a reference to a local is caught by `-Wall` (`-Wreturn-local-addr`)
- for what the compiler misses, run with `-fsanitize=address`

---

## Static locals are thread-safe ("magic statics")

```cpp magic.cpp
#include "tracer.h"

Tracer& instance() {
    static Tracer t("singleton");
    return t;
}
```

```sh
g++ -std=c++20 -O2 -c magic.cpp -o magic.o
objdump -dr --no-show-raw-insn -C magic.o | grep -E "R_X86_64_PLT32|>:"
```

```output
0000000000000000 <instance()>:
			42: R_X86_64_PLT32	__cxa_guard_acquire-0x4
			67: R_X86_64_PLT32	__printf_chk-0x4
			7d: R_X86_64_PLT32	__cxa_atexit-0x4
			85: R_X86_64_PLT32	__cxa_guard_release-0x4
0000000000000000 <Tracer::~Tracer()>:
			1a: R_X86_64_PLT32	__printf_chk-0x4
0000000000000000 <instance() [clone .cold]>:
			4: R_X86_64_PLT32	__cxa_guard_abort-0x4
			c: R_X86_64_PLT32	_Unwind_Resume-0x4
```

- slow path (first call): `__cxa_guard_acquire`, construct, register the destructor with `__cxa_atexit`, `__cxa_guard_release`
- if the constructor throws, the cold path calls `__cxa_guard_abort` so a later call can retry

---

## The fast path is one byte test

```sh
objdump -d --no-show-raw-insn -C magic.o | head -22
```

```output
0000000000000000 <instance()>:
   0:	endbr64
   4:	push   %rbp
   5:	push   %rbx
   6:	lea    0x0(%rip),%rbx        # d <instance()+0xd>
   d:	sub    $0x8,%rsp
  11:	movzbl 0x0(%rip),%eax        # 18 <instance()+0x18>
  18:	test   %al,%al
  1a:	je     30 <instance()+0x30>
  1c:	add    $0x8,%rsp
  20:	mov    %rbx,%rax
  23:	pop    %rbx
  24:	pop    %rbp
  25:	ret
  26:	cs nopw 0x0(%rax,%rax,1)
  30:	lea    0x0(%rip),%rbp        # 37 <instance()+0x37>
```

(trimmed: objdump's header lines are left out.) Once built, a call loads the guard byte (`movzbl`), tests it and returns `&t`.

Turn the locking off and the guard calls disappear. Only do this if no two threads can race on the first call:

```sh
g++ -std=c++20 -O2 -fno-threadsafe-statics -c magic.cpp -o magic2.o
objdump -dr --no-show-raw-insn -C magic2.o | grep -E "R_X86_64_PLT32|>:"
```

```output
0000000000000000 <instance()>:
			3d: R_X86_64_PLT32	__printf_chk-0x4
			5a: R_X86_64_PLT32	__cxa_atexit-0x4
0000000000000000 <Tracer::~Tracer()>:
			1a: R_X86_64_PLT32	__printf_chk-0x4
```

---

## Cheat sheet

- **storage duration** = how long the memory exists; **lifetime** = when the object in it is alive
- **automatic**: until the block ends, destroyed in reverse order, on every exit path (not `std::exit`)
- **static global**: built before `main` (order across files is unspecified), destroyed after it
- **static local**: built on first use, thread-safe since C++11, destroyed after `main`
- **thread_local**: one per thread, built lazily on first use in that thread
- **dynamic**: from `new` to `delete`, nothing else ends it; use `std::unique_ptr`
- **members**: base first, then declaration order (not initializer-list order); destroyed in reverse
- **temporaries**: die at the end of the full expression, unless bound directly to a `const&` or `&&`
- never let a reference or pointer outlive its object

Next: **cpp03**, value categories.
