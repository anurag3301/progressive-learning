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

AddressSanitizer (`-fsanitize=address`) ships with g++ on Ubuntu; `stdbuf` comes with coreutils. Each program is one self-contained `.cpp` file.

---

## A reference is a pointer underneath

```cpp refptr.cpp
// A reference parameter and a pointer parameter compile to the same code.
void inc_ref(int& x) { ++x; }
void inc_ptr(int* x) { ++*x; }
```

```sh
g++ -O2 -S refptr.cpp -o - | grep -v '^\s*\.\(cfi\|file\|ident\|section\|size\|type\|p2align\|globl\|text\)'
```

```output
_Z7inc_refRi:
.LFB0:
	endbr64
	addl	$1, (%rdi)
	ret
.LFE0:
_Z7inc_ptrPi:
.LFB1:
	endbr64
	addl	$1, (%rdi)
	ret
.LFE1:
```

(trimmed: the `.note.gnu.property` block at the end is left out.)

- both functions are the same instructions: add 1 to the memory `rdi` points at
- only the mangled names differ: `Ri` = reference to int, `Pi` = pointer to int
- at the language level a reference must be bound, can't be re-bound, and is never null

---

## What a reference may bind to

```cpp bind.cpp
#include <string>
std::string make() { return "temporary"; }

int main() {
    int a = 1;
    int& r1 = a;              // ok: lvalue
    int& r2 = 42;             // error: 42 is not an lvalue
    int& r3 = a + 1;          // error: a + 1 is a temporary
    const int& r4 = a + 1;    // ok: const& binds a temporary
    std::string& s1 = make(); // error
    (void)r1; (void)r2; (void)r3; (void)r4; (void)s1;
}
```

```sh
g++ -std=c++20 -c bind.cpp -o /dev/null
```

```output
bind.cpp: In function ‘int main()’:
bind.cpp:7:15: error: cannot bind non-const lvalue reference of type ‘int&’ to an rvalue of type ‘int’
    7 |     int& r2 = 42;             // error: 42 is not an lvalue
      |               ^~
bind.cpp:8:17: error: cannot bind non-const lvalue reference of type ‘int&’ to an rvalue of type ‘int’
    8 |     int& r3 = a + 1;          // error: a + 1 is a temporary
      |               ~~^~~
bind.cpp:10:27: error: cannot bind non-const lvalue reference of type ‘std::string&’ {aka ‘std::__cxx11::basic_string<char>&’} to an rvalue of type ‘std::string’ {aka ‘std::__cxx11::basic_string<char>’}
   10 |     std::string& s1 = make(); // error
      |                       ~~~~^~
```

- `T&` binds only lvalues; three errors, one per temporary
- `const int& r4 = a + 1` (line 9) compiles: `const T&` binds anything

---

## Lifetime extension, and where it stops

```cpp extend.cpp
#include <iostream>
#include <string>

std::string make() { return "temporary"; }

int main() {
    const std::string& s = make();   // the temporary lives as long as s
    std::string&& t = make();        // rvalue refs extend too
    t += "!";
    std::cout << s << " " << t << "\n";
}
```

```sh
g++ -std=c++20 -Wall extend.cpp -o extend && ./extend
```

```output
temporary temporary!
```

```cpp extend2.cpp
#include <iostream>
#include <string>

std::string make() { return "temporary"; }
const std::string& first(const std::string& s) { return s; }

int main() {
    const std::string& r = first(make());   // temporary dies at the ;
    std::cout << r << "\n";
}
```

```sh
g++ -std=c++20 -Wall -g -fsanitize=address extend2.cpp -o extend2 && ./extend2 2>&1 | head -6
```

```output
=================================================================
==1645==ERROR: AddressSanitizer: stack-use-after-scope on address 0x767508a00030 at pc 0x76750b27f05f bp 0x7ffde5348030 sp 0x7ffde53477d8
READ of size 9 at 0x767508a00030 thread T0
    #0 0x76750b27f05e in fwrite ../../../../src/libsanitizer/sanitizer_common/sanitizer_common_interceptors.inc:1110
    #1 0x76750af56dc3 in std::basic_ostream<char, std::char_traits<char> >& std::__ostream_insert<char, std::char_traits<char> >(std::basic_ostream<char, std::char_traits<char> >&, char const*, long) (/lib/x86_64-linux-gnu/libstdc++.so.6+0x156dc3) (BuildId: 753c6c8608b61d4e67be8f0c890e03e0aa046b8b)
    #2 0x5f3b2df306da in main /tmp/sl_cpp04_references_const/extend2.cpp:9
```

- binding a temporary **directly** to `const&` or `&&` keeps it alive as long as the reference
- through a function returning a reference, nothing is extended: `-Wall` is silent, ASan catches the read of the dead string (9 bytes, `"temporary"`) on line 9

---

## Returning a reference to a local

```cpp dangle_local.cpp
#include <iostream>

int& bad() {
    int x = 42;
    return x;          // returns a reference to a dead local
}

int main() {
    int& r = bad();
    std::cout << r << "\n";
}
```

```sh
g++ -std=c++20 -Wall -O0 dangle_local.cpp -o dangle_local; stdbuf -o0 ./dangle_local; echo "exit $?"
```

```output
dangle_local.cpp: In function ‘int& bad()’:
dangle_local.cpp:5:12: warning: reference to local variable ‘x’ returned [-Wreturn-local-addr]
    5 |     return x;          // returns a reference to a dead local
      |            ^
dangle_local.cpp:4:9: note: declared here
    4 |     int x = 42;
      |         ^
Segmentation fault (core dumped)
exit 139
```

The compiler warns (`-Wreturn-local-addr`), and the program crashes. Treat this warning as an error.

---

## Why it crashes: GCC returns null

```sh
g++ -std=c++20 -Wall -O2 dangle_local.cpp -o dangle_local2; ./dangle_local2; echo "exit $?"
g++ -O2 -S dangle_local.cpp -o - 2>/dev/null | grep -A5 '^_Z3badv:' | grep -v cfi
```

```output
Segmentation fault (core dumped)
exit 139
_Z3badv:
.LFB2057:
	endbr64
	xorl	%eax, %eax
	ret
```

(trimmed: the same warning as before is left out.)

- `bad()` is just `xor eax, eax; ret`: GCC deliberately returns a **null** address so the bug crashes early
- that's GCC's choice, not a language rule; another compiler may return a real stack address and you'd read garbage

---

## A dangling reference the compiler can't see

```cpp vec_dangle.cpp
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3};
    int& first = v[0];            // reference into the vector's buffer
    std::cout << "capacity " << v.capacity() << "\n";
    v.push_back(4);               // full: reallocates, frees old buffer
    std::cout << "capacity " << v.capacity() << "\n";
    std::cout << first << "\n";   // reads freed memory
}
```

```sh
g++ -std=c++20 -Wall -O2 vec_dangle.cpp -o vec_plain && ./vec_plain
```

```output
capacity 3
capacity 6
-1122576816
```

- `push_back` on a full vector allocates a new buffer (capacity 3 to 6) and frees the old one
- `first` still points into the freed buffer: no warning, no crash, just a wrong number (different on every run)

---

## AddressSanitizer finds it

```sh
g++ -std=c++20 -Wall -g -fsanitize=address vec_dangle.cpp -o vec_asan && ./vec_asan; echo "exit $?"
```

```output
==1917==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010 at pc 0x5be20bbf175d bp 0x7ffcce8ea240 sp 0x7ffcce8ea230
READ of size 4 at 0x502000000010 thread T0
    #0 0x5be20bbf175c in main /tmp/sl_cpp04_references_const/vec_dangle.cpp:10

0x502000000010 is located 0 bytes inside of 12-byte region [0x502000000010,0x50200000001c)
freed by thread T0 here:
    #7 0x5be20bbf286b in std::vector<int, std::allocator<int> >::push_back(int&&) /usr/include/c++/13/bits/stl_vector.h:1299
    #8 0x5be20bbf16c6 in main /tmp/sl_cpp04_references_const/vec_dangle.cpp:8

previously allocated by thread T0 here:
    #6 0x5be20bbf1a0e in std::vector<int, std::allocator<int> >::vector(std::initializer_list<int>, std::allocator<int> const&) /usr/include/c++/13/bits/stl_vector.h:682
    #7 0x5be20bbf15d8 in main /tmp/sl_cpp04_references_const/vec_dangle.cpp:5

SUMMARY: AddressSanitizer: heap-use-after-free /tmp/sl_cpp04_references_const/vec_dangle.cpp:10 in main
=>0x502000000000: fa fa[fd]fd fa fa fa fa fa fa fa fa fa fa fa fa
  Heap left redzone:       fa
  Freed heap region:       fd
==1917==ABORTING
exit 1
```

(trimmed: most stack frames, the rest of the shadow map and its legend are left out.)

- **what**: a 4-byte read (one `int`) on line 10
- **freed where**: inside `push_back`, line 8; **allocated where**: the constructor, line 5
- shadow memory marks the old 12-byte buffer `fd` (freed), surrounded by `fa` redzones
- fix: keep an index, or take the reference after the last `push_back`

---

## const and pointers: two different things

```cpp ptrconst.cpp
int main() {
    int a = 1, b = 2;
    const int* p = &a;       // pointer to const int (same as int const*)
    int* const q = &a;       // const pointer to int
    p = &b;                  // ok: the pointer itself may change
    *p = 3;                  // error: the pointee is const through p
    *q = 3;                  // ok: the pointee is not const
    q = &b;                  // error: q itself is const
}
```

```sh
g++ -std=c++20 -c ptrconst.cpp -o /dev/null
```

```output
ptrconst.cpp: In function ‘int main()’:
ptrconst.cpp:6:8: error: assignment of read-only location ‘* p’
    6 |     *p = 3;                  // error: the pointee is const through p
      |     ~~~^~~
ptrconst.cpp:8:7: error: assignment of read-only variable ‘q’
    8 |     q = &b;                  // error: q itself is const
      |     ~~^~~~
```

Read right to left: `p` is a pointer to const int, `q` is a const pointer to int.

---

## const member functions

```cpp constmem.cpp
#include <type_traits>

struct Counter {
    int n = 0;
    void bump() { ++n; }
    int get() const {
        static_assert(std::is_same_v<decltype(this), const Counter*>);
        return n;
    }
    void oops() const { ++n; }          // error: this is const Counter*
};

int main() {
    const Counter c;
    c.get();                            // ok
    c.bump();                           // error: bump is not const
}
```

```sh
g++ -std=c++20 -c constmem.cpp -o /dev/null
```

```output
constmem.cpp: In member function ‘void Counter::oops() const’:
constmem.cpp:10:27: error: increment of member ‘Counter::n’ in read-only object
   10 |     void oops() const { ++n; }          // error: this is const Counter*
      |                           ^
constmem.cpp: In function ‘int main()’:
constmem.cpp:16:11: error: passing ‘const Counter’ as ‘this’ argument discards qualifiers [-fpermissive]
   16 |     c.bump();                           // error: bump is not const
      |     ~~~~~~^~
constmem.cpp:5:10: note:   in call to ‘void Counter::bump()’
    5 |     void bump() { ++n; }
      |          ^~~~
```

- in a `const` member function, `this` is `const Counter*` (the `static_assert` passes)
- on a const object you can only call const member functions

---

## Overloading on const

```cpp overload.cpp
#include <cstdio>

class Buffer {
    int data[4] = {10, 20, 30, 40};
public:
    int& operator[](int i) {
        std::puts("non-const operator[]");
        return data[i];
    }
    const int& operator[](int i) const {
        std::puts("const operator[]");
        return data[i];
    }
};

void print(const Buffer& b) { std::printf("b[1] = %d\n", b[1]); }

int main() {
    Buffer b;
    b[1] = 99;          // picks the non-const overload
    print(b);           // inside print, b is const
}
```

```sh
g++ -std=c++20 -Wall overload.cpp -o overload && ./overload
```

```output
non-const operator[]
const operator[]
b[1] = 99
```

The same object picks a different overload when seen through a `const&`. This is why a const `std::vector` only gives read access.

---

## mutable: logical constness

```cpp cache.cpp
#include <cstdio>
#include <mutex>
#include <string>

class Doc {
    std::string text_;
    mutable std::mutex m_;           // locking does not change the value
    mutable bool cached_ = false;    // cache: invisible to callers
    mutable std::size_t words_ = 0;
public:
    explicit Doc(std::string t) : text_(std::move(t)) {}
    std::size_t words() const {
        std::lock_guard<std::mutex> lock(m_);
        if (!cached_) {
            std::puts("counting...");
            words_ = 1;
            for (char c : text_) words_ += (c == ' ');
            cached_ = true;
        }
        return words_;
    }
};

int main() {
    const Doc d("const is a promise to the caller");
    std::printf("%zu words\n", d.words());
    std::printf("%zu words\n", d.words());
}
```

```sh
g++ -std=c++20 -Wall cache.cpp -o cache && ./cache
```

```output
counting...
7 words
7 words
```

- `counting...` appears once: the const `words()` fills a `mutable` cache
- the mutex is needed because callers may call const functions from several threads at once

---

## const_cast: legal only if the object isn't const

```cpp constcast.cpp
#include <cstdio>

const int global = 1;                // may live in read-only memory

void legal(const int* p) {
    int* q = const_cast<int*>(p);    // fine: the object is not const
    *q = 5;
}

int main() {
    int plain = 1;
    legal(&plain);
    std::printf("plain = %d\n", plain);

    const int local = 1;
    int* p = const_cast<int*>(&local);
    *p = 2;                          // undefined behaviour
    std::printf("local = %d, *p = %d\n", local, *p);

    int* g = const_cast<int*>(&global);
    *g = 2;                          // undefined behaviour
    std::printf("global = %d\n", global);
}
```

---

## Undefined behaviour, two ways

```sh
g++ -std=c++20 -Wall -O0 constcast.cpp -o cc0 && stdbuf -o0 ./cc0; echo "exit $?"
g++ -std=c++20 -Wall -O2 constcast.cpp -o cc2 && ./cc2; echo "exit $?"
```

```output
plain = 5
local = 1, *p = 2
Segmentation fault (core dumped)
exit 139
plain = 5
local = 1, *p = 2
global = 1
exit 0
```

- `plain = 5`: casting away const is fine when the object itself is not const
- `local = 1, *p = 2`: one object, two values; the compiler used the constant `1` without reading memory
- the const `global` sits in read-only memory: `-O0` crashes on the write, `-O2` assumes the write never happens and prints 1

---

## Cheat sheet

- a reference is an alias: must be bound, can't be re-bound, no null; in machine code it's usually a pointer
- `T&` binds lvalues, `const T&` binds anything, `T&&` binds rvalues
- a temporary bound **directly** to a reference lives as long as the reference; not through a function call
- never return a reference to a local (`-Wreturn-local-addr`); never hold a reference into a container across a reallocation
- build tests with `-fsanitize=address` so dangling references fail loudly
- `const int* p`: can't write `*p`; `int* const q`: can't move `q`; read right to left
- mark member functions `const` whenever possible; you can overload on const
- `mutable` is for caches and mutexes (logical constness), and must be thread-safe
- writing to an object **defined** const is undefined behaviour, whatever `const_cast` says

Next: **cpp05**, RAII and the rule of zero, three and five.
