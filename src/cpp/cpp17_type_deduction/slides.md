<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ and clang++ (any versions with C++20; these outputs are from **g++ 13.3** and **clang 18** on Ubuntu 24.04, x86-64).

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Most programs print types with this helper. It cuts the type out of GCC's `__PRETTY_FUNCTION__`, so the spellings are GCC's. Save it as `type_name.h` next to every `.cpp` from the next slides.

```cpp type_name.h
// type_name.h: the compiler's own spelling of a type, from __PRETTY_FUNCTION__.
// GCC prints "... [with T = const int&; std::string_view = ...]".
#pragma once
#include <string_view>

template <typename T>
constexpr std::string_view type_name() {
    std::string_view p = __PRETTY_FUNCTION__;
    auto b = p.find("T = ") + 4;
    auto e = p.find("; ", b);              // GCC: "; std::string_view = ..."
    if (e == std::string_view::npos) e = p.rfind(']');
    return p.substr(b, e - b);
}
```

---

## Make the compiler confess a type

`TD` is declared but never defined, so declaring a `TD<X>` variable fails, and the error names `X`.

```cpp td.cpp
// td.cpp: make the compiler print a deduced type, in an error message.
// TD is declared but never defined, so naming TD<X> as a variable type fails.
template <typename T> class TD;

int main() {
    const int cx = 42;
    const int& rx = cx;
    auto a = rx;          // ?
    auto& b = rx;         // ?
    auto&& c = cx;        // ?
    auto&& d = 42;        // ?
    TD<decltype(a)> ta;
    TD<decltype(b)> tb;
    TD<decltype(c)> tc;
    TD<decltype(d)> td;
}
```

```sh
g++ -std=c++20 -c td.cpp -o /dev/null 2>&1 | grep -E 'error'
clang++ -std=c++20 -c td.cpp -o /dev/null 2>&1 | grep -E 'error'
```

```output
td.cpp:12:21: error: aggregate ‘TD<int> ta’ has incomplete type and cannot be defined
td.cpp:13:21: error: aggregate ‘TD<const int&> tb’ has incomplete type and cannot be defined
td.cpp:14:21: error: aggregate ‘TD<const int&> tc’ has incomplete type and cannot be defined
td.cpp:15:21: error: aggregate ‘TD<int&&> td’ has incomplete type and cannot be defined
td.cpp:12:21: error: implicit instantiation of undefined template 'TD<int>'
td.cpp:13:21: error: implicit instantiation of undefined template 'TD<const int &>'
td.cpp:14:21: error: implicit instantiation of undefined template 'TD<const int &>'
td.cpp:15:21: error: implicit instantiation of undefined template 'TD<int &&>'
4 errors generated.
```

- `auto a = rx` is a plain **int**: reference and const dropped
- `auto& b = rx` and `auto&& c = cx` are **const int&**
- `auto&& d = 42` is **int&&**
- the first four lines are g++, the last five clang (same types, its own wording)

---

## Template argument deduction: the program

Four templates, one per parameter form, each printing `T` and the parameter's type. Every argument goes to all four.

```cpp deduce.cpp
// deduce.cpp: what T and the parameter type become, for four parameter forms.
#include <cstdio>
#include <string_view>
#include "type_name.h"

#define SHOW(form) std::printf("  %-12s T = %-22.*s param = %.*s\n", form, \
    (int)type_name<T>().size(), type_name<T>().data(),                     \
    (int)type_name<decltype(param)>().size(), type_name<decltype(param)>().data())

template <typename T> void by_value(T param)       { SHOW("f(T)"); }
template <typename T> void by_ref(T& param)        { SHOW("f(T&)"); }
template <typename T> void by_cref(const T& param) { SHOW("f(const T&)"); }
template <typename T> void by_fwd(T&& param)       { SHOW("f(T&&)"); }

void func(int, double) {}

#define ALL(arg, label)                     \
    std::printf("%s\n", label);             \
    by_value(arg); by_ref(arg); by_cref(arg); by_fwd(arg);

int main() {
    int x = 27;
    const int cx = x;
    const int& rx = x;
    const char name[] = "J. P. Briggs";
    ALL(x, "int x");
    ALL(cx, "const int cx");
    ALL(rx, "const int& rx");
    std::printf("27 (a prvalue; f(T&) cannot take it)\n");
    by_value(27); by_cref(27); by_fwd(27);
    ALL(name, "const char name[13]");
    ALL(func, "void func(int, double)");
}
```

---

## References keep const, by-value drops it

```sh
g++ -std=c++20 -O2 -Wall deduce.cpp -o deduce && ./deduce
```

```output
int x
  f(T)         T = int                    param = int
  f(T&)        T = int                    param = int&
  f(const T&)  T = int                    param = const int&
  f(T&&)       T = int&                   param = int&
const int cx
  f(T)         T = int                    param = int
  f(T&)        T = const int              param = const int&
  f(const T&)  T = int                    param = const int&
  f(T&&)       T = const int&             param = const int&
const int& rx
  f(T)         T = int                    param = int
  f(T&)        T = const int              param = const int&
  f(const T&)  T = int                    param = const int&
  f(T&&)       T = const int&             param = const int&
27 (a prvalue; f(T&) cannot take it)
  f(T)         T = int                    param = int
  f(const T&)  T = int                    param = const int&
  f(T&&)       T = int                    param = int&&
```

- `f(T&)`: the reference of `rx` is ignored, its **const is kept** in `T`
- `f(const T&)`: the const is in the pattern, so `T` is plain `int` every time; it also takes the prvalue `27`
- `f(T)`: a copy, so reference **and** top-level const are dropped: always `int`
- `f(T&&)`: an lvalue makes `T` itself a reference (`int&`, `const int&`); the rvalue `27` gives `T = int`, `param = int&&`

---

## Arrays and functions decay, unless taken by reference

The same run, continued:

```output
const char name[13]
  f(T)         T = const char*            param = const char*
  f(T&)        T = const char [13]        param = const char (&)[13]
  f(const T&)  T = char [13]              param = const char (&)[13]
  f(T&&)       T = const char (&)[13]     param = const char (&)[13]
void func(int, double)
  f(T)         T = void (*)(int, double)  param = void (*)(int, double)
  f(T&)        T = void(int, double)      param = void (&)(int, double)
  f(const T&)  T = void(int, double)      param = void (&)(int, double)
  f(T&&)       T = void (&)(int, double)  param = void (&)(int, double)
```

- by value, the array decays to `const char*` and the function to `void (*)(int, double)`
- by reference, `T` is the whole array type `const char [13]`, size included (this is how `std::size` works)
- `f(T&&)`: a function name is an lvalue, so `T` is a function reference

---

## auto, braces, decltype, decltype(auto)

```cpp autos.cpp
// autos.cpp: auto, braces, decltype and decltype(auto), checked by the compiler.
#include <cstdio>
#include <initializer_list>
#include <type_traits>
#include <utility>
#include "type_name.h"

#define P(expr_type) std::printf("  %-26s %.*s\n", #expr_type, \
    (int)type_name<expr_type>().size(), type_name<expr_type>().data())

struct Point { int x; int y; };

int main() {
    int x = 27;
    const int cx = x;
    const int& rx = cx;
    std::printf("auto\n");
    auto a1 = rx;   P(decltype(a1));     // const and & dropped
    auto& a2 = rx;  P(decltype(a2));     // const kept
    auto&& a3 = x;  P(decltype(a3));     // lvalue: int&
    auto&& a4 = 27; P(decltype(a4));     // rvalue: int&&
    auto a5 = &cx;  P(decltype(a5));     // low-level const kept
    std::printf("braces\n");
    auto b1 = {27};     P(decltype(b1));
    auto b2{27};        P(decltype(b2));
    auto b3 = {1, 2};   P(decltype(b3));
    std::printf("decltype\n");
    P(decltype(x));
    P(decltype((x)));
    P(decltype(rx));
    P(decltype(x + 1));
    P(decltype(std::move(x)));
    Point pt{1, 2};
    const Point& cp = pt;
    P(decltype(cp.x));
    P(decltype((cp.x)));
    std::printf("decltype(auto)\n");
    decltype(auto) d1 = rx;    P(decltype(d1));
    decltype(auto) d2 = (x);   P(decltype(d2));
    decltype(auto) d3 = x + 1; P(decltype(d3));
    static_assert(std::is_same_v<decltype(a1), int>);
    static_assert(std::is_same_v<decltype(b1), std::initializer_list<int>>);
    static_assert(std::is_same_v<decltype((x)), int&>);
}
```

---

## Run it

```sh
g++ -std=c++20 -O2 -Wall autos.cpp -o autos && ./autos
```

```output
auto
  decltype(a1)               int
  decltype(a2)               const int&
  decltype(a3)               int&
  decltype(a4)               int&&
  decltype(a5)               const int*
braces
  decltype(b1)               std::initializer_list<int>
  decltype(b2)               int
  decltype(b3)               std::initializer_list<int>
decltype
  decltype(x)                int
  decltype((x))              int&
  decltype(rx)               const int&
  decltype(x + 1)            int
  decltype(std::move(x))     int&&
  decltype(cp.x)             int
  decltype((cp.x))           const int&
decltype(auto)
  decltype(d1)               const int&
  decltype(d2)               int&
  decltype(d3)               int
```

- `auto` follows the template rules: `a1` drops `const&`, `a5` keeps the **low-level** const of `const int*`
- `auto b1 = {27}` is `std::initializer_list<int>`; `auto b2{27}` is `int` (C++17 rule)
- `decltype(x)` is `int`, but `decltype((x))` is `int&`: parentheses make a name an lvalue expression
- `decltype(cp.x)` is the member's declared type; `decltype((cp.x))` is `const int&`
- `decltype(auto)` deduces with the decltype rules: `d1` keeps `const int&`, `d2 = (x)` is `int&`

---

## A template does not deduce from braces

```cpp braced.cpp
// braced.cpp: auto deduces std::initializer_list from braces; a template does not.
#include <initializer_list>

template <typename T> void f(T param) {}
template <typename T> void g(std::initializer_list<T> param) {}

int main() {
    auto x = {1, 2, 3};   // OK: std::initializer_list<int>
    g({1, 2, 3});         // OK: T = int
    f({1, 2, 3});         // error: T cannot be deduced from a braced list
}
```

```sh
g++ -std=c++20 -c braced.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -5
```

```output
braced.cpp:10:6: error: no matching function for call to ‘f(<brace-enclosed initializer list>)’
   10 |     f({1, 2, 3});         // error: T cannot be deduced from a braced list
braced.cpp:4:28: note: candidate: ‘template<class T> void f(T)’
braced.cpp:4:28: note:   template argument deduction/substitution failed:
braced.cpp:10:6: note:   couldn’t deduce template parameter ‘T’
```

`auto x = {1, 2, 3}` and `g` with a `std::initializer_list<T>` parameter are fine; only `f(T)` fails.

---

## decltype(auto) and a dangling reference

```cpp dangle.cpp
// dangle.cpp: decltype(auto) plus parentheses returns a reference to a local.
#include <cstdio>
#include <utility>
#include <vector>

decltype(auto) ok() {
    int value = 42;
    return value;          // decltype(value) = int: returned by value
}

decltype(auto) bad() {
    int value = 42;
    return (value);        // decltype((value)) = int&: a dangling reference
}

// the intended use: forward exactly what operator[] returns
template <typename C, typename I>
decltype(auto) at(C&& c, I i) { return std::forward<C>(c)[i]; }

int main() {
    std::setvbuf(stdout, nullptr, _IONBF, 0);   // print before a crash
    std::vector<int> v{1, 2, 3};
    at(v, 1) = 20;                              // int&: assignable
    std::printf("v[1]  = %d\n", v[1]);
    std::printf("ok()  = %d\n", ok());
    std::printf("bad() = %d\n", bad());
}
```

`at` forwards exactly what `operator[]` returns. `bad` returns `(value)`, an lvalue, so its return type is `int&` to a dead local.

---

## Two compilers, two outcomes

```sh
g++ -std=c++20 -O0 -Wall dangle.cpp -o dangle 2>&1 | grep -E 'warning|note'
./dangle
clang++ -std=c++20 -O0 dangle.cpp -o dangle_clang 2>&1 | grep -E 'warning'
./dangle_clang
```

```output
dangle.cpp:13:13: warning: reference to local variable ‘value’ returned [-Wreturn-local-addr]
dangle.cpp:12:9: note: declared here
v[1]  = 20
ok()  = 42
Segmentation fault (core dumped)
dangle.cpp:13:13: warning: reference to stack memory associated with local variable 'value' returned [-Wreturn-stack-address]
1 warning generated.
v[1]  = 20
ok()  = 42
bad() = 42
```

- both compilers warn: **reference to a local returned**
- `at(v, 1) = 20` changed the vector, because `decltype(auto)` returned `int&`
- the g++ build crashes in `bad()`; the clang build prints `bad() = 42`, as if nothing were wrong
- same source, two results: undefined behaviour. Never ignore this warning

---

## typeid is not a deduction tool

```cpp typeid.cpp
// typeid.cpp: typeid(...).name() is not a type-deduction tool.
#include <cstdio>
#include <typeinfo>
#include "type_name.h"

template <typename T> void f(const T& param) {
    std::printf("typeid: T = %-4s param = %-4s   ", typeid(T).name(), typeid(param).name());
    std::printf("compiler: T = %.*s, param = %.*s\n",
                (int)type_name<T>().size(), type_name<T>().data(),
                (int)type_name<decltype(param)>().size(), type_name<decltype(param)>().data());
}

int main() {
    const int* p = nullptr;
    f(p);
    f(42);
}
```

```sh
g++ -std=c++20 -O2 -Wall typeid.cpp -o typeid && ./typeid
echo PKi | c++filt -t
```

```output
typeid: T = PKi  param = PKi    compiler: T = const int*, param = const int* const&
typeid: T = i    param = i      compiler: T = int, param = const int&
int const*
```

- `typeid` gives mangled names; `c++filt -t` decodes `PKi` as `int const*`
- for `f(42)` typeid says `param` is `i` (int), the compiler says `const int&`: typeid strips references and top-level const

---

## CTAD and a proxy

```cpp ctad.cpp
// ctad.cpp: class template argument deduction (C++17), and auto with a proxy.
#include <cstdio>
#include <mutex>
#include <string_view>
#include <utility>
#include <vector>
#include "type_name.h"

#define P(x) std::printf("  %-6s %.*s\n", #x, (int)type_name<decltype(x)>().size(), type_name<decltype(x)>().data())

template <typename T>
struct Wrapper {
    T value;
};
Wrapper(const char*) -> Wrapper<std::string_view>;   // a user-written deduction guide

std::vector<bool> flags() { return {true, false, true}; }

int main() {
    std::vector v{1, 2, 3};
    std::vector w{v};               // a copy: vector<int>, not vector<vector<int>>
    std::vector ww{v, v};           // two elements: vector<vector<int>>
    std::pair p{1, 2.5};
    Wrapper s{"text"};
    std::mutex m;
    std::lock_guard lock{m};
    P(v); P(w); P(ww); P(p); P(s); P(lock);

    auto b = flags()[0];            // not bool!
    bool c = flags()[0];
    std::printf("auto b = flags()[0];  b is %.*s\n", (int)type_name<decltype(b)>().size(), type_name<decltype(b)>().data());
    std::printf("bool c = flags()[0];  c = %d\n", c);
}
```

```sh
g++ -std=c++20 -O2 -Wall ctad.cpp -o ctad && ./ctad
```

```output
  v      std::vector<int, std::allocator<int> >
  w      std::vector<int, std::allocator<int> >
  ww     std::vector<std::vector<int, std::allocator<int> >, std::allocator<std::vector<int, std::allocator<int> > > >
  p      std::pair<int, double>
  s      Wrapper<std::basic_string_view<char> >
  lock   std::lock_guard<std::mutex>
auto b = flags()[0];  b is std::_Bit_reference
bool c = flags()[0];  c = 1
```

- `std::vector w{v}` is a **copy** of `v` (`vector<int>`); `ww{v, v}` is a vector of vectors
- the deduction guide turns `Wrapper s{"text"}` into `Wrapper<std::string_view>`
- `auto b = flags()[0]` is a `std::_Bit_reference` into a temporary that is already destroyed; `bool c` converts in time and is `1`

---

## Cheat sheet

- `f(T&)` / `f(const T&)`: the argument's reference is ignored, its const is kept (in `T` or in the pattern)
- `f(T)`: a copy, so reference and top-level const are dropped; low-level const stays
- `f(T&&)`: an lvalue makes `T` an lvalue reference, an rvalue makes `T` plain
- arrays and functions decay by value, keep their full type by reference
- `auto` uses the template rules, except `auto x = {…}` is a `std::initializer_list`
- `decltype(name)` is the declared type; `decltype((name))` and other lvalue expressions give `T&`
- `decltype(auto)` returns exactly the expression's type: never `return (local);`
- to see a deduced type, use the `TD` trick or `static_assert(std::is_same_v<…>)`, not `typeid`
- watch out for proxies like `vector<bool>::reference` with `auto`

Next: **cpp18**, compile-time computation with constexpr, consteval and constinit.
