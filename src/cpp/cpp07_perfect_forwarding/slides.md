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

Several programs include this helper, which prints every construction, copy and move. Save it as `tracer.h` next to the `.cpp` files.

```cpp tracer.h
// tracer.h: a type that prints every construction, copy and move.
#pragma once
#include <cstdio>
#include <string>
#include <utility>

struct Tracer {
    std::string name;
    Tracer(const char* n) : name(n) { std::printf("  ctor(%s)\n", n); }
    Tracer(const Tracer& o) : name(o.name) { std::printf("  copy(%s)\n", name.c_str()); }
    Tracer(Tracer&& o) noexcept : name(std::move(o.name)) { std::printf("  move(%s)\n", name.c_str()); }
};
```

---

## What T becomes, and reference collapsing

```cpp collapse.cpp
// collapse.cpp: what T becomes for a forwarding reference T&&, and the
// four reference-collapsing rules.
#include <cstdio>
#include <type_traits>
#include <utility>

template <class T>
void show(T&&) { std::puts(__PRETTY_FUNCTION__); }

int main() {
    int a = 1;
    const int c = 2;
    show(a);              // lvalue int
    show(c);              // lvalue const int
    show(3);              // prvalue
    show(std::move(a));   // xvalue

    using L = int&;
    using R = int&&;
    static_assert(std::is_same_v<L&,  int&>);    // &  &  -> &
    static_assert(std::is_same_v<L&&, int&>);    // &  && -> &
    static_assert(std::is_same_v<R&,  int&>);    // && &  -> &
    static_assert(std::is_same_v<R&&, int&&>);   // && && -> &&
    std::puts("all four collapsing rules hold");
}
```

```sh
g++ -std=c++20 -O2 -Wall collapse.cpp -o collapse && ./collapse
```

```output
void show(T&&) [with T = int&]
void show(T&&) [with T = const int&]
void show(T&&) [with T = int]
void show(T&&) [with T = int]
all four collapsing rules hold
```

- an **lvalue** makes `T` a reference (`int&`, `const int&`), so `T&&` collapses to `int&`
- an **rvalue** (prvalue or xvalue) makes `T` a plain `int`, so the parameter is `int&&`
- collapsing: any `&` wins; only `&& &&` stays `&&`

---

## Passing it on: copy, forward, or move

```cpp forward.cpp
// forward.cpp: a wrapper that passes its argument on, three ways.
#include "tracer.h"

void take(Tracer t) { (void)t; }    // by value: we see a copy or a move

template <class T>
void no_forward(T&& x) { take(x); }                     // x is an lvalue: always copies

template <class T>
void with_forward(T&& x) { take(std::forward<T>(x)); }  // keeps the caller's category

template <class T>
void always_move(T&& x) { take(std::move(x)); }         // steals even from lvalues

int main() {
    Tracer a("a");
    std::puts("no_forward(a):");               no_forward(a);
    std::puts("no_forward(Tracer(\"t1\")):");   no_forward(Tracer("t1"));
    std::puts("with_forward(a):");             with_forward(a);
    std::puts("with_forward(Tracer(\"t2\")):"); with_forward(Tracer("t2"));
    std::puts("always_move(a):");              always_move(a);
    std::printf("a.name is now \"%s\"\n", a.name.c_str());
}
```

---

## Run it

```sh
g++ -std=c++20 -O2 -Wall forward.cpp -o forward && ./forward
```

```output
  ctor(a)
no_forward(a):
  copy(a)
no_forward(Tracer("t1")):
  ctor(t1)
  copy(t1)
with_forward(a):
  copy(a)
with_forward(Tracer("t2")):
  ctor(t2)
  move(t2)
always_move(a):
  move(a)
a.name is now ""
```

- a named parameter is an **lvalue**, so `no_forward` copies even the temporary `t1`
- `std::forward<T>` copies the lvalue `a` and moves the temporary `t2`: the caller's category survives
- `std::move` moves from the caller's `a`, which is left empty
- inside libstdc++, `forward` is just one cast: `static_cast<_Tp&&>(__t)`

---

## Variadic forwarding: a logging make_unique

```cpp make_logged.cpp
// make_logged.cpp: a factory that logs and then perfectly forwards its
// arguments to T's constructor, like std::make_unique does.
#include <memory>
#include <vector>
#include "tracer.h"

struct Order {
    Tracer customer;
    std::vector<int> items;
    Order(Tracer c, std::vector<int> i) : customer(std::move(c)), items(std::move(i)) {
        std::printf("  Order(%s, %zu items)\n", customer.name.c_str(), items.size());
    }
};

template <class T, class... Args>
std::unique_ptr<T> make_logged(Args&&... args) {
    std::printf("%s\n", __PRETTY_FUNCTION__);
    return std::unique_ptr<T>(new T(std::forward<Args>(args)...));
}

template <class T, class... Args>
std::unique_ptr<T> make_unforwarded(Args&&... args) {
    return std::unique_ptr<T>(new T(args...));    // the bug: args are lvalues here
}

int main() {
    Tracer ada("ada");
    std::vector<int> v = {3, 1};
    auto a = make_logged<Order>(ada, v);                                  // lvalues
    auto b = make_logged<Order>(Tracer("linus"), std::vector<int>{7, 7, 2, 9});  // rvalues
    auto t = make_logged<Tracer>("direct");                               // const char[7]
    std::puts("make_unforwarded<Order>(Tracer(\"grace\"), ...):");
    auto c = make_unforwarded<Order>(Tracer("grace"), std::vector<int>{5});
}
```

---

## Run it

```sh
g++ -std=c++20 -O2 -Wall make_logged.cpp -o make_logged && ./make_logged
```

```output
  ctor(ada)
std::unique_ptr<_Tp> make_logged(Args&& ...) [with T = Order; Args = {Tracer&, std::vector<int, std::allocator<int> >&}]
  copy(ada)
  move(ada)
  Order(ada, 2 items)
  ctor(linus)
std::unique_ptr<_Tp> make_logged(Args&& ...) [with T = Order; Args = {Tracer, std::vector<int, std::allocator<int> >}]
  move(linus)
  move(linus)
  Order(linus, 4 items)
std::unique_ptr<_Tp> make_logged(Args&& ...) [with T = Tracer; Args = {const char (&)[7]}]
  ctor(direct)
make_unforwarded<Order>(Tracer("grace"), ...):
  ctor(grace)
  copy(grace)
  move(grace)
  Order(grace, 1 items)
```

- lvalues deduce `Args` as references and are copied once; rvalues deduce plain types and are only moved
- the second `move` in each case is `Order`'s own `customer(std::move(c))`
- a string literal is forwarded as `const char (&)[7]` and builds the `Tracer` in place
- without `std::forward`, the temporary `grace` is **copied**: that is the bug

---

## std::make_unique is exactly this

```sh
grep -n -B1 -A4 '^    make_unique(_Args&&... __args)' /usr/include/c++/13/bits/unique_ptr.h
```

```output
1068-    inline __detail::__unique_ptr_t<_Tp>
1069:    make_unique(_Args&&... __args)
1070-    { return unique_ptr<_Tp>(new _Tp(std::forward<_Args>(__args)...)); }
1071-
1072-  /** Create an array owned by a `unique_ptr`.
1073-   *  @tparam _Tp An array type of unknown bound, such as `U[]`.
```

And `std::forward` itself:

```sh
grep -n -B2 -A6 'forward(typename std::remove_reference<_Tp>::type& __t)' /usr/include/c++/13/bits/move.h
```

```output
68-    _GLIBCXX_NODISCARD
69-    constexpr _Tp&&
70:    forward(typename std::remove_reference<_Tp>::type& __t) noexcept
71-    { return static_cast<_Tp&&>(__t); }
```

(trimmed: the comment lines after it are left out.) With `_Tp = Tracer&` the cast collapses to `Tracer&`; with `_Tp = Tracer` it is `Tracer&&`.

---

## push_back vs emplace_back

```cpp emplace.cpp
// emplace.cpp: push_back vs emplace_back.
#include <vector>
#include "tracer.h"

int main() {
    std::vector<Tracer> v;
    v.reserve(8);                                  // no reallocation noise
    std::puts("push_back(Tracer(\"a\")):");      v.push_back(Tracer("a"));
    std::puts("emplace_back(\"b\"):");           v.emplace_back("b");
    std::puts("Tracer c(\"c\"):");             Tracer c("c");
    std::puts("push_back(c):");                  v.push_back(c);
    std::puts("emplace_back(c):");               v.emplace_back(c);
    std::puts("emplace_back(std::move(c)):");    v.emplace_back(std::move(c));
    std::puts("push_back(\"e\"):");              v.push_back("e");
}
```

```sh
g++ -std=c++20 -O2 -Wall emplace.cpp -o emplace && ./emplace
```

```output
push_back(Tracer("a")):
  ctor(a)
  move(a)
emplace_back("b"):
  ctor(b)
Tracer c("c"):
  ctor(c)
push_back(c):
  copy(c)
emplace_back(c):
  copy(c)
emplace_back(std::move(c)):
  move(c)
push_back("e"):
  ctor(e)
  move(e)
```

- `emplace_back("b")` forwards the arguments and constructs **in place**: one ctor, no move
- given an existing object, both do the same thing (copy, or move with `std::move`)
- `push_back("e")` builds a temporary first, then moves it in

---

## emplace_back can call explicit constructors

```cpp explicit.cpp
// explicit.cpp: emplace_back direct-initializes, so it can call explicit
// constructors; push_back copy-initializes and refuses. -DPUSH fails to compile.
#include <cstdio>
#include <vector>

int main() {
    std::vector<std::vector<int>> vv;
    vv.emplace_back(10);        // explicit vector(size_type): ten zeros
#ifdef PUSH
    vv.push_back(10);           // error: no implicit conversion from int
#endif
    std::printf("vv[0].size() = %zu, vv[0][9] = %d\n", vv[0].size(), vv[0][9]);
}
```

```sh
g++ -std=c++20 -O2 -Wall explicit.cpp -o explicit && ./explicit
g++ -std=c++20 -fsyntax-only -DPUSH explicit.cpp 2>&1 | grep error | head -2
```

```output
vv[0].size() = 10, vv[0][9] = 0
explicit.cpp:10:17: error: no matching function for call to ‘std::vector<std::vector<int> >::push_back(int)’
   10 |     vv.push_back(10);           // error: no implicit conversion from int
```

- `emplace_back(10)` made a vector of **ten zeros**, not a vector holding 10: easy to do by accident
- `push_back(10)` refuses, because that constructor is `explicit`

---

## Mistake: T&& that is not a forwarding reference

```cpp not_forwarding.cpp
// not_forwarding.cpp: T&& is a forwarding reference only when T is deduced
// for this very call. Expected to FAIL to compile.
#include <string>
#include <utility>

template <class T>
struct Box {
    T value;
    void set(T&& x) { value = std::move(x); }   // T is fixed by Box<T>: plain rvalue ref
};

int main() {
    Box<std::string> b;
    std::string s = "hello";
    b.set(std::string("temp"));   // OK: rvalue
    b.set(s);                     // error: s is an lvalue
}
```

```sh
g++ -std=c++20 -fsyntax-only not_forwarding.cpp 2>&1 | grep -E 'error|note' | head -4
```

```output
not_forwarding.cpp:16:11: error: cannot bind rvalue reference of type ‘std::__cxx11::basic_string<char>&&’ to lvalue of type ‘std::string’ {aka ‘std::__cxx11::basic_string<char>’}
   16 |     b.set(s);                     // error: s is an lvalue
not_forwarding.cpp:9:18: note:   initializing argument 1 of ‘void Box<T>::set(T&&) [with T = std::__cxx11::basic_string<char>]’
```

`T` was fixed when `Box<std::string>` was named, so `set` takes a plain `std::string&&`. Only a `T` deduced for this very call makes a forwarding reference.

---

## Mistake: forwarding the same argument twice

```cpp twice.cpp
// twice.cpp: forwarding the same argument twice moves from it twice.
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

std::vector<std::string> names, audit;

template <class S>
void record(S&& s) {
    names.push_back(std::forward<S>(s));   // may move from s
    audit.push_back(std::forward<S>(s));   // bug: s may be moved-from now
}

int main() {
    std::string n = "a name long enough for the heap";
    record(n);                             // lvalue: both copy, fine
    record(std::string("another long name, on the heap"));
    for (std::size_t i = 0; i < 2; ++i)
        std::printf("names[%zu] = \"%s\"   audit[%zu] = \"%s\"\n",
                    i, names[i].c_str(), i, audit[i].c_str());
}
```

```sh
g++ -std=c++20 -O2 -Wall twice.cpp -o twice && ./twice
```

```output
names[0] = "a name long enough for the heap"   audit[0] = "a name long enough for the heap"
names[1] = "another long name, on the heap"   audit[1] = ""
```

- with an lvalue, both `forward`s copy, so the bug hides
- with an rvalue, the first `forward` moves the string out; `audit[1]` gets the empty leftover
- forward **once**, at the last use

---

## Mistake: the forwarding constructor hijacks copying

```cpp hijack.cpp
// hijack.cpp: a forwarding constructor beats the copy constructor for a
// non-const lvalue. Expected to FAIL to compile; -DFIXED adds the constraint.
#include <string>
#include <type_traits>
#include <utility>

struct Person {
    std::string name;
    template <class S>
#ifdef FIXED
        requires (!std::is_same_v<std::remove_cvref_t<S>, Person>)
#endif
    explicit Person(S&& n) : name(std::forward<S>(n)) {}
    Person(const Person&) = default;
};

int main() {
    Person p("ada");
    const Person cp("grace");
    Person ok(cp);   // const lvalue: the copy constructor is an exact match
    Person bad(p);   // non-const lvalue: the template (S = Person&) is a better match
}
```

---

## Hijack: the error and the fix

```sh
g++ -std=c++20 -fsyntax-only hijack.cpp 2>&1 | grep -E 'error|required from' | head -4
g++ -std=c++20 -fsyntax-only -DFIXED hijack.cpp && echo 'hijack.cpp -DFIXED: compiles'
```

```output
hijack.cpp:21:17:   required from here
hijack.cpp:13:30: error: no matching function for call to ‘std::__cxx11::basic_string<char>::basic_string(Person&)’
/usr/include/c++/13/bits/basic_string.h:792:30:   required from ‘Person::Person(S&&) [with S = Person&]’
hijack.cpp:21:17:   required from here
hijack.cpp -DFIXED: compiles
```

- for a non-const `p`, `S = Person&` is an exact match; the copy constructor needs `const` added, so it loses
- the template then tries to build a `std::string` from a `Person` and fails
- the `requires` clause takes the template out of the race when `S` is `Person`

---

## Mistake: braced lists cannot be forwarded

```cpp braced.cpp
// braced.cpp: a braced list has no type, so it cannot be deduced and
// forwarded. Expected to FAIL to compile.
#include <memory>
#include <vector>

int main() {
    auto ok = std::make_unique<std::vector<int>>(std::initializer_list<int>{1, 2, 3});
    auto bad = std::make_unique<std::vector<int>>({1, 2, 3});
}
```

```sh
g++ -std=c++20 -fsyntax-only braced.cpp 2>&1 | grep -E 'error|deduce' | head -6
```

```output
braced.cpp:8:50: error: no matching function for call to ‘make_unique<std::vector<int, std::allocator<int> > >(<brace-enclosed initializer list>)’
/usr/include/c++/13/bits/unique_ptr.h:1053:11: error: no type named ‘__array’ in ‘struct std::__detail::_MakeUniq<std::vector<int> >’
/usr/include/c++/13/bits/unique_ptr.h:1055:11: error: no type named ‘__invalid_type’ in ‘struct std::__detail::_MakeUniq<std::vector<int> >’
```

`{1, 2, 3}` has no type, so `Args` cannot be deduced. Name the type yourself with `std::initializer_list<int>{...}`, as on line 7. The same applies to `emplace_back`.

---

## Cheat sheet

- `T&&` with `T` **deduced for this call** (and `auto&&`) is a forwarding reference; `T&&` in a class template member is not
- lvalue argument: `T` = `X&`; rvalue argument: `T` = `X`
- reference collapsing: any `&` wins, only `&& &&` gives `&&`
- a named parameter is always an lvalue; `std::forward<T>(x)` restores the caller's category with one `static_cast`
- `std::move` always casts to rvalue; use it for things you own, `std::forward` for forwarding references
- `make_unique`, `make_shared` and `emplace_back` are variadic forwarding: `std::forward<Args>(args)...`
- forward each argument **once**, at its last use
- constrain forwarding constructors so they do not hijack copying; braced lists cannot be forwarded

Next: **cpp08**, std::unique_ptr inside out.
