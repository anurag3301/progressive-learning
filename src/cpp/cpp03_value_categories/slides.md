<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ (C++17 or newer). These outputs are from Ubuntu 24.04:

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Each program is a single self-contained `.cpp` file; everything is built with `-std=c++17` unless a slide says otherwise.

---

## Asking the compiler for the category

`decltype((e))` (double parentheses) gives `T&` for an lvalue, `T&&` for an xvalue and plain `T` for a prvalue. A small template turns that into a word.

```cpp category.cpp
// Prints the value category of an expression, using decltype((expr)).
#include <cstdio>
#include <utility>

template <class T> struct cat      { static constexpr const char* name = "prvalue"; };
template <class T> struct cat<T&>  { static constexpr const char* name = "lvalue"; };
template <class T> struct cat<T&&> { static constexpr const char* name = "xvalue"; };

#define SHOW(e) std::printf("%-24s %s\n", #e, cat<decltype((e))>::name)

struct S { int m; };
int  val()  { return 1; }
int& ref()  { static int g; return g; }
int&& rref() { static int g; return std::move(g); }

int main() {
    int x = 0;
    int a[3] = {};
    S s{};
    int&& r = 5;
    SHOW(x);
    SHOW(42);
    SHOW(x + 1);
    SHOW(++x);
    SHOW(x++);
    SHOW(a[0]);
    SHOW("hi");
    SHOW(val());
    SHOW(ref());
    SHOW(rref());
    SHOW(std::move(x));
    SHOW(static_cast<int&&>(x));
    SHOW(s.m);
    SHOW(S{}.m);
    SHOW(std::move(s).m);
    SHOW(r);
}
```

---

## The categories, printed

```sh
g++ -std=c++17 category.cpp -o category && ./category
```

```output
x                        lvalue
42                       prvalue
x + 1                    prvalue
++x                      lvalue
x++                      prvalue
a[0]                     lvalue
"hi"                     lvalue
val()                    prvalue
ref()                    lvalue
rref()                   xvalue
std::move(x)             xvalue
static_cast<int&&>(x)    xvalue
s.m                      lvalue
S{}.m                    xvalue
std::move(s).m           xvalue
r                        lvalue
```

- `++x` returns `x` itself (lvalue); `x++` returns the old value (prvalue)
- a string literal is an **lvalue**: an array that lives for the whole program
- calls follow the return type: by value = prvalue, `T&` = lvalue, `T&&` = xvalue
- a member of a temporary (`S{}.m`) is an xvalue
- `r` is declared `int&&`, but the **expression** `r` is an lvalue: it has a name

---

## std::move is only a cast

```sh
grep -n -B3 -A1 'move(_Tp&& __t)' /usr/include/c++/13/bits/move.h
```

```output
94-  template<typename _Tp>
95-    _GLIBCXX_NODISCARD
96-    constexpr typename std::remove_reference<_Tp>::type&&
97:    move(_Tp&& __t) noexcept
98-    { return static_cast<typename std::remove_reference<_Tp>::type&&>(__t); }
```

`std::move` moves nothing. It is a `static_cast` to `T&&`, turning an lvalue into an xvalue. The moving happens later, if a move constructor or a `T&&` overload gets picked.

---

## T& does not bind to a temporary

```cpp bad_bind.cpp
// A non-const lvalue reference cannot bind to an rvalue.
struct Widget { int id = 0; };

void h(Widget&) {}

int main() {
    h(Widget{});
}
```

```sh
g++ -std=c++17 bad_bind.cpp -o bad_bind
```

```output
bad_bind.cpp: In function ‘int main()’:
bad_bind.cpp:7:7: error: cannot bind non-const lvalue reference of type ‘Widget&’ to an rvalue of type ‘Widget’
    7 |     h(Widget{});
      |       ^~~~~~~~
bad_bind.cpp:4:8: note:   initializing argument 1 of ‘void h(Widget&)’
    4 | void h(Widget&) {}
      |        ^~~~~~~
```

Deliberate: changing a temporary that dies at the semicolon is almost always a bug. `const T&` binds to anything; `T&&` binds only to rvalues.

---

## Three overloads: which one wins?

```cpp overloads.cpp
// Which overload does each expression pick?
#include <cstdio>
#include <utility>

struct Widget { int id = 0; };

void f(Widget&)       { std::puts("  -> f(Widget&)"); }
void f(const Widget&) { std::puts("  -> f(const Widget&)"); }
void f(Widget&&)      { std::puts("  -> f(Widget&&)"); }

Widget make() { return Widget{}; }

void sink(Widget&& w) {
    std::puts("inside sink: f(w)");
    f(w);                 // w has a name: it is an lvalue
    std::puts("inside sink: f(std::move(w))");
    f(std::move(w));
}

int main() {
    Widget w;
    const Widget cw;
    std::puts("f(w)");             f(w);
    std::puts("f(cw)");            f(cw);
    std::puts("f(Widget{})");      f(Widget{});
    std::puts("f(make())");        f(make());
    std::puts("f(std::move(w))");  f(std::move(w));
    std::puts("f(std::move(cw))"); f(std::move(cw));
    sink(Widget{});
}
```

---

## Overload results

```sh
g++ -std=c++17 overloads.cpp -o overloads && ./overloads
```

```output
f(w)
  -> f(Widget&)
f(cw)
  -> f(const Widget&)
f(Widget{})
  -> f(Widget&&)
f(make())
  -> f(Widget&&)
f(std::move(w))
  -> f(Widget&&)
f(std::move(cw))
  -> f(const Widget&)
inside sink: f(w)
  -> f(Widget&)
inside sink: f(std::move(w))
  -> f(Widget&&)
```

- prvalues (`Widget{}`, `make()`) and xvalues (`std::move(w)`) behave the same: both are rvalues and pick `Widget&&`
- `std::move(cw)` is a `const Widget&&`, which cannot bind to `Widget&&`: it falls back to `const Widget&`, so in real code it **copies silently**
- inside `sink`, `w` has type `Widget&&` but is an **lvalue**: you must `std::move` it again to pass it on

---

## The usual pair: const T& and T&&

```cpp two.cpp
// Only const T& and T&&: the classic copy/move pair.
#include <cstdio>
#include <utility>

struct Widget { int id = 0; };

void g(const Widget&) { std::puts("  -> g(const Widget&)  (copy)"); }
void g(Widget&&)      { std::puts("  -> g(Widget&&)       (move)"); }

int main() {
    Widget w;
    std::puts("g(w)");            g(w);
    std::puts("g(Widget{})");     g(Widget{});
    std::puts("g(std::move(w))"); g(std::move(w));
}
```

```sh
g++ -std=c++17 two.cpp -o two && ./two
```

```output
g(w)
  -> g(const Widget&)  (copy)
g(Widget{})
  -> g(Widget&&)       (move)
g(std::move(w))
  -> g(Widget&&)       (move)
```

This is how `std::vector::push_back` is declared. The argument's category decides, at compile time, whether you pay for a copy.

---

## C++17: a prvalue is not an object yet

```cpp elision.cpp
// C++17: a prvalue is not an object yet, so no copy or move is needed.
#include <cstdio>

struct Pinned {
    Pinned()              { std::puts("Pinned()"); }
    Pinned(const Pinned&) = delete;
    Pinned(Pinned&&)      = delete;
    ~Pinned()             { std::puts("~Pinned()"); }
    int v = 7;
};

Pinned make() { return Pinned{}; }

int main() {
    Pinned p = make();
    Pinned q = Pinned(Pinned(Pinned()));
    std::printf("p.v = %d\n", p.v);
    const Pinned& r = Pinned{};   // temporary materialized, lifetime extended
    std::printf("r.v = %d, then main ends\n", r.v);
}
```

```sh
g++ -std=c++17 elision.cpp -o elision && ./elision
```

```output
Pinned()
Pinned()
p.v = 7
Pinned()
r.v = 7, then main ends
~Pinned()
~Pinned()
~Pinned()
```

- `Pinned` can be neither copied nor moved, yet returning it by value works
- `p` and `q` are each constructed **once**, directly in place
- the third object is a temporary bound to `const&`: its life is extended to the end of `main`

---

## The same file as C++14

```sh
g++ -std=c++14 elision.cpp -o elision14
```

```output
elision.cpp: In function ‘Pinned make()’:
elision.cpp:12:24: error: use of deleted function ‘Pinned::Pinned(Pinned&&)’
   12 | Pinned make() { return Pinned{}; }
      |                        ^~~~~~~~
elision.cpp:7:5: note: declared here
    7 |     Pinned(Pinned&&)      = delete;
      |     ^~~~~~
elision.cpp: In function ‘int main()’:
elision.cpp:15:21: error: use of deleted function ‘Pinned::Pinned(Pinned&&)’
   15 |     Pinned p = make();
      |                     ^
elision.cpp:7:5: note: declared here
    7 |     Pinned(Pinned&&)      = delete;
      |     ^~~~~~
elision.cpp:16:38: error: use of deleted function ‘Pinned::Pinned(Pinned&&)’
   16 |     Pinned q = Pinned(Pinned(Pinned()));
      |                                      ^
elision.cpp:7:5: note: declared here
    7 |     Pinned(Pinned&&)      = delete;
      |     ^~~~~~
```

Before C++17, eliding the copy was only an optimization: the move constructor still had to exist. Since C++17 it is guaranteed.

---

## Don't std::move a returned local

```cpp pessimize.cpp
// A common mistake: std::move on a returned local.
#include <string>
#include <utility>

std::string build() {
    std::string s = "a fairly long string, no small-string buffer";
    return std::move(s);
}

int main() { return build().size() > 0 ? 0 : 1; }
```

```sh
g++ -std=c++17 -Wall -c pessimize.cpp -o pessimize.o
```

```output
pessimize.cpp: In function ‘std::string build()’:
pessimize.cpp:7:21: warning: moving a local object in a return statement prevents copy elision [-Wpessimizing-move]
    7 |     return std::move(s);
      |            ~~~~~~~~~^~~
pessimize.cpp:7:21: note: remove ‘std::move’ call
```

`return s;` lets the compiler build `s` directly in the caller, and if it can't, it already treats `s` as an rvalue. `std::move(s)` turns it into an xvalue and blocks that.

---

## Cheat sheet

- every expression has a **type** and a **value category**; they are independent
- **lvalue**: has identity (a name, an address); **xvalue**: has identity but may be moved from; **prvalue**: a pure value / initializer
- glvalue = lvalue + xvalue; rvalue = xvalue + prvalue
- `decltype((e))` reveals it: `T&` lvalue, `T&&` xvalue, `T` prvalue
- `std::move` is just a cast to xvalue; it moves nothing
- `T&` binds modifiable lvalues, `const T&` binds anything, `T&&` binds rvalues only
- a **named** rvalue reference is an lvalue; `std::move` a const object copies silently
- since C++17 a prvalue initializes its target directly: no copy or move needed, even if they are deleted
- `return local;` never `return std::move(local);`

Next: **cpp04**, references and const correctness.
