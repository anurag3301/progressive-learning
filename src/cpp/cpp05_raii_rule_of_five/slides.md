<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ (C++20) and `strace` (these runs used strace 6.8). Outputs are from Ubuntu 24.04 under WSL 2:

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Every program is built with the same flags. Set them once in your shell:

```sh
CXX="g++ -std=c++20 -O0 -g -Wall -Wextra"
```

The fd programs open `/dev/null` and `/etc/hostname`, which exist on any normal Linux system.

---

## Ask the compiler what it declared

```cpp traits.cpp
// What does the compiler give each type? Ask the type traits.
#include <cstdio>
#include <memory>
#include <string>
#include <type_traits>
#include <utility>

struct Plain   { std::string s; };                       // declares nothing
struct HasDtor { std::string s; ~HasDtor() {} };         // user-declared destructor
struct HasMove {                                         // user-declared move ctor
    std::string s;
    HasMove() = default;
    HasMove(HasMove&&) = default;
};
struct HasUnique { std::unique_ptr<int> p; };            // move-only member

template <class T>
void row(const char* name) {
    std::printf("%-9s  copy %d  move %d  nothrow-move %d  copy= %d  move= %d\n", name,
                std::is_copy_constructible_v<T>, std::is_move_constructible_v<T>,
                std::is_nothrow_move_constructible_v<T>,
                std::is_copy_assignable_v<T>, std::is_move_assignable_v<T>);
}

int main() {
    row<Plain>("Plain");
    row<HasDtor>("HasDtor");
    row<HasMove>("HasMove");
    row<HasUnique>("HasUnique");

    // Does "move" really move? Look at the source string afterwards.
    Plain p{"a string long enough to live on the heap"};
    Plain p2 = std::move(p);
    HasDtor d{"a string long enough to live on the heap"};
    HasDtor d2 = std::move(d);
    std::printf("Plain   after move: source size %zu\n", p.s.size());
    std::printf("HasDtor after move: source size %zu\n", d.s.size());

#ifdef TRY_COPY
    HasMove m1;
    HasMove m2 = m1;   // copy of a type that declared a move ctor
#endif
}
```

---

## The traits, printed

```sh
$CXX traits.cpp -o traits && ./traits
```

```output
Plain      copy 1  move 1  nothrow-move 1  copy= 1  move= 1
HasDtor    copy 1  move 1  nothrow-move 0  copy= 1  move= 1
HasMove    copy 0  move 1  nothrow-move 1  copy= 0  move= 0
HasUnique  copy 0  move 1  nothrow-move 1  copy= 0  move= 1
Plain   after move: source size 0
HasDtor after move: source size 40
```

- `Plain` declares nothing and gets everything
- `HasDtor`: an empty destructor removes the implicit move; "move" still compiles because it falls back to the **copy** (source keeps all 40 characters, and `nothrow-move` is 0)
- `HasMove`: declaring a move constructor **deletes** both copies and suppresses move assignment
- `HasUnique`: a move-only member makes the whole class move-only

---

## The compiler explains itself

```sh
$CXX -DTRY_COPY traits.cpp -o traits_err 2>&1 | grep -E 'error|note' | head -6
$CXX -Wdeprecated-copy-dtor -c traits.cpp -o /dev/null 2>&1 | grep -E 'warning|note' | head -4
```

```output
traits.cpp:41:18: error: use of deleted function ‘constexpr HasMove::HasMove(const HasMove&)’
traits.cpp:10:8: note: ‘constexpr HasMove::HasMove(const HasMove&)’ is implicitly declared as deleted because ‘HasMove’ declares a move constructor or move assignment operator
traits.cpp:35:29: warning: implicitly-declared ‘constexpr HasDtor::HasDtor(const HasDtor&)’ is deprecated [-Wdeprecated-copy-dtor]
traits.cpp:9:33: note: because ‘HasDtor’ has user-provided ‘HasDtor::~HasDtor()’
```

- **deleted** is not "missing": the deleted copy takes part in overload resolution, and picking it is an error
- line 35 is `HasDtor d2 = std::move(d);`: the warning confirms that "move" used the implicit copy

---

## Way 0: a destructor and nothing else

```cpp fd_naive.cpp
// Way 0: a destructor and nothing else. The compiler-generated copy copies the int.
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>

class Fd {
public:
    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}
    ~Fd() {
        if (::close(fd_) != 0)
            std::printf("close(%d) failed: %s\n", fd_, std::strerror(errno));
    }
    int get() const { return fd_; }
private:
    int fd_;
};

int main(int argc, char**) {
    int other = -1;
    {
        Fd a("/dev/null");
        {
            Fd b = a;                       // implicit copy: b.fd_ = a.fd_
            std::printf("a=%d b=%d\n", a.get(), b.get());
        }                                   // ~b closes fd 3
        if (argc > 1) {                     // "reuse" mode
            other = ::open("/etc/hostname", O_RDONLY);
            std::printf("other file got fd %d\n", other);
        }
    }                                       // ~a closes fd 3 again
    if (other >= 0) {
        char c;
        if (::read(other, &c, 1) < 0)
            std::printf("read(other) failed: %s\n", std::strerror(errno));
    }
}
```

The implicit copy constructor copies the **number**, not the open file.

---

## Double close

```sh
$CXX fd_naive.cpp -o fd_naive && ./fd_naive
strace -e trace=openat,close ./fd_naive 2>&1 >/dev/null | sed -n '/dev\/null/,$p'
```

```output
a=3 b=3
close(3) failed: Bad file descriptor
openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3
close(3)                                = 0
close(3)                                = -1 EBADF (Bad file descriptor)
+++ exited with 0 +++
```

(the `strace` line sends the program's own output to `/dev/null` and starts the trace at its first `open`.)

- both objects hold fd 3; `~b` closes it, then `~a` closes it **again** and gets `EBADF`
- here we were lucky: nothing else was using fd 3

---

## Closing somebody else's file

```sh
./fd_naive reuse
strace -e trace=openat,close,read ./fd_naive reuse 2>&1 >/dev/null | sed -n '/dev\/null/,$p'
```

```output
a=3 b=3
other file got fd 3
read(other) failed: Bad file descriptor
openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3
close(3)                                = 0
openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 3
close(3)                                = 0
read(3, 0x7ffc6780d1e0, 1)              = -1 EBADF (Bad file descriptor)
+++ exited with 0 +++
```

- the kernel hands out the lowest free number, so `/etc/hostname` also gets fd 3
- `~a`'s close now **succeeds**: it closed the other file
- the failure shows up later, in an unrelated `read`, far from the real bug

---

## Way 1: the rule of three

```cpp fd_three.cpp
// Way 1: the rule of three. Destructor, copy constructor, copy assignment.
#include <cstdio>
#include <fcntl.h>
#include <unistd.h>
#include <utility>

class Fd {
public:
    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}
    ~Fd() { if (fd_ >= 0) ::close(fd_); }
    Fd(const Fd& o) : fd_(o.fd_ >= 0 ? ::dup(o.fd_) : -1) {}   // deep copy
    Fd& operator=(Fd o) noexcept {      // copy-and-swap: o is already a copy
        std::swap(fd_, o.fd_);
        return *this;
    }                                   // ~o closes our old fd
    int get() const { return fd_; }
private:
    int fd_;
};

int main() {
    Fd a("/dev/null");
    Fd b = a;                  // copy ctor: dup
    Fd c("/etc/hostname");
    c = a;                     // copy assignment: dup, then close c's old fd
    std::printf("a=%d b=%d c=%d\n", a.get(), b.get(), c.get());
}
```

- copy = `dup`: a second descriptor for the same open file
- copy assignment by **copy-and-swap**: the parameter is the copy, made before anything changes (strong exception guarantee, self-assignment safe)

---

## Every fd closed exactly once

```sh
$CXX fd_three.cpp -o fd_three && ./fd_three
strace -e trace=openat,dup,close ./fd_three 2>&1 >/dev/null | sed -n '/dev\/null/,$p'
```

```output
a=3 b=4 c=6
openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3
dup(3)                                  = 4
openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 5
dup(3)                                  = 6
close(5)                                = 0
close(6)                                = 0
close(4)                                = 0
close(3)                                = 0
+++ exited with 0 +++
```

- `b = a` is `dup(3) = 4`
- `c = a` is `dup(3) = 6`, then `close(5)`: the parameter's destructor closes c's old file
- at the end of `main`: c, b, a closed in reverse order, each once

---

## Way 2: the rule of five

```cpp fd_five.cpp
// Way 2: the rule of five. Add move constructor and move assignment.
// Build with -DMOVE_NOEXCEPT= to see what a vector does when moves may throw.
#include <cstdio>
#include <fcntl.h>
#include <type_traits>
#include <unistd.h>
#include <utility>
#include <vector>

#ifndef MOVE_NOEXCEPT
#define MOVE_NOEXCEPT noexcept
#endif

class Fd {
public:
    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}
    ~Fd() { reset(); }
    Fd(const Fd& o) : fd_(o.fd_ >= 0 ? ::dup(o.fd_) : -1) {}
    Fd& operator=(const Fd& o) {
        Fd tmp(o);                          // copy-and-swap
        std::swap(fd_, tmp.fd_);
        return *this;
    }
    Fd(Fd&& o) MOVE_NOEXCEPT : fd_(std::exchange(o.fd_, -1)) {}
    Fd& operator=(Fd&& o) MOVE_NOEXCEPT {
        if (this != &o) { reset(); fd_ = std::exchange(o.fd_, -1); }
        return *this;
    }
    int get() const { return fd_; }
private:
    void reset() { if (fd_ >= 0) ::close(fd_); fd_ = -1; }
    int fd_;
};

int main() {
    std::printf("nothrow move: %d\n", std::is_nothrow_move_constructible_v<Fd>);
    Fd a("/dev/null");
    Fd b = std::move(a);                    // steals fd, a becomes -1
    std::printf("after move: a=%d b=%d\n", a.get(), b.get());

    std::vector<Fd> v;
    v.push_back(std::move(b));              // capacity 1
    v.emplace_back("/etc/hostname");        // grows: moves or copies the old element
    std::printf("v[0]=%d v[1]=%d\n", v[0].get(), v[1].get());
}
```

A move steals the number with `std::exchange` and leaves `-1`, a **moved-from state** the destructor understands.

---

## noexcept moves: the vector moves

```sh
$CXX fd_five.cpp -o fd_five && ./fd_five
strace -e trace=openat,dup,close ./fd_five 2>&1 >/dev/null | sed -n '/dev\/null/,$p'
```

```output
nothrow move: 1
after move: a=-1 b=3
v[0]=3 v[1]=4
openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3
openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 4
close(3)                                = 0
close(4)                                = 0
+++ exited with 0 +++
```

- after the move, `a` holds `-1` and `b` holds 3
- `emplace_back` grows the vector from capacity 1, and the old element is **moved**: no `dup` at all
- two opens, two closes

---

## Without noexcept: the vector copies

```sh
$CXX -DMOVE_NOEXCEPT= fd_five.cpp -o fd_five_throwing && ./fd_five_throwing
strace -e trace=openat,dup,close ./fd_five_throwing 2>&1 >/dev/null | sed -n '/dev\/null/,$p'
```

```output
nothrow move: 0
after move: a=-1 b=3
v[0]=5 v[1]=4
openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3
openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 4
dup(3)                                  = 5
close(3)                                = 0
close(5)                                = 0
close(4)                                = 0
+++ exited with 0 +++
```

- same code, only `noexcept` removed: the trait says 0
- on growth the vector **copies** (`dup(3) = 5`, then `close(3)`), so `v[0]` is now fd 5
- a move that might throw halfway would break `push_back`'s strong guarantee, so the vector won't risk it

---

## Way 3: the rule of zero

```cpp fd_zero.cpp
// Way 3: the rule of zero. unique_ptr with a custom deleter owns the fd;
// the class that uses it writes no special members at all.
#include <cstddef>
#include <cstdio>
#include <fcntl.h>
#include <memory>
#include <string>
#include <type_traits>
#include <unistd.h>
#include <utility>

struct FdCloser {
    struct pointer {                        // unique_ptr stores this instead of int*
        int fd = -1;
        pointer(std::nullptr_t = nullptr) {}
        pointer(int f) : fd(f) {}
        explicit operator bool() const { return fd >= 0; }
        friend bool operator==(pointer, pointer) = default;
    };
    void operator()(pointer p) const noexcept { ::close(p.fd); }
};
using UniqueFd = std::unique_ptr<int, FdCloser>;

struct Logger {                             // rule of zero: nothing declared
    UniqueFd fd;
    std::string name;
};

int main() {
    static_assert(!std::is_copy_constructible_v<Logger>);
    static_assert(std::is_nothrow_move_constructible_v<Logger>);
    Logger a{UniqueFd(::open("/dev/null", O_RDONLY)), "null-log"};
    Logger b = std::move(a);
    std::printf("a.fd=%d b.fd=%d\n", a.fd.get().fd, b.fd.get().fd);
    std::printf("sizeof(UniqueFd)=%zu sizeof(int)=%zu\n", sizeof(UniqueFd), sizeof(int));
#ifdef TRY_COPY
    Logger c = b;
#endif
}
```

- the deleter's nested `pointer` type lets `unique_ptr` hold an `int` fd instead of an `int*`
- `Logger` declares **no** special members; the static asserts prove it is move-only with a noexcept move

---

## Rule of zero, run

```sh
$CXX fd_zero.cpp -o fd_zero && ./fd_zero
strace -e trace=openat,close ./fd_zero 2>&1 >/dev/null | sed -n '/dev\/null/,$p'
$CXX -DTRY_COPY fd_zero.cpp -o fd_zero_err 2>&1 | grep -E 'error|note' | head -6
```

```output
a.fd=-1 b.fd=3
sizeof(UniqueFd)=4 sizeof(int)=4
openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3
close(3)                                = 0
+++ exited with 0 +++
fd_zero.cpp:37:16: error: use of deleted function ‘Logger::Logger(const Logger&)’
fd_zero.cpp:24:8: note: ‘Logger::Logger(const Logger&)’ is implicitly deleted because the default definition would be ill-formed:
fd_zero.cpp:24:8: error: use of deleted function ‘std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&) [with _Tp = int; _Dp = FdCloser]’
/usr/include/c++/13/bits/unique_ptr.h:522:7: note: declared here
```

- one open, exactly one close; the moved-from `a` holds `-1`
- `UniqueFd` is 4 bytes, the same as an `int`: the empty deleter costs nothing
- copying `Logger` fails because its `unique_ptr` member can't be copied: the member decides for the class

---

## Cheat sheet

- **RAII**: acquire in the constructor, release in the destructor; runs on every exit path
- six special members: default ctor, dtor, copy ctor/assign, move ctor/assign
- declaring a dtor or a copy op **suppresses the implicit moves**: "moves" silently become copies
- declaring a move op **deletes** the implicit copies
- **rule of three**: a raw resource with a destructor needs copy ctor and copy assignment too (or `= delete` them)
- **rule of five**: add moves that leave the source empty, and mark them `noexcept`, or `std::vector` will copy instead
- copy-and-swap gives strong exception safety and handles self-assignment
- **rule of zero**: wrap the resource once (`std::unique_ptr` + deleter, containers) and declare nothing elsewhere
- unsure what you got? ask with type traits and `static_assert`

Next: **cpp06**, move semantics.
