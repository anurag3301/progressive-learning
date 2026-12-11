<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ (C++20; these outputs are from **g++ 13.3** with libstdc++ 13 on Ubuntu 24.04) and, for one slide, **clang++** (clang 18.1 was used).

Put every file from the next slides in one folder. All commands below share these two lines, so run them first, in the same shell:

```sh
mkdir -p out
CXX="g++ -std=c++20 -O2 -Wall -Wextra"
```

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

---

## printf has no idea what you passed

C varargs carry no types. Here the two arguments are swapped by mistake.

```cpp printf_bad.cpp
// cpp20: C varargs know nothing about types. Arguments swapped by mistake.
#include <cstdio>

int main() {
    std::printf("x = %d, name = %s\n", "Ada", 42);
}
```

```sh
$CXX printf_bad.cpp -o printf_bad > out/printf_bad.txt 2>&1; echo "exit status $?"
grep -E 'warning' out/printf_bad.txt
./printf_bad; echo "exit status $?"
```

```output
exit status 0
printf_bad.cpp:5:23: warning: format ‘%d’ expects argument of type ‘int’, but argument 2 has type ‘const char*’ [-Wformat=]
printf_bad.cpp:5:34: warning: format ‘%s’ expects argument of type ‘char*’, but argument 3 has type ‘int’ [-Wformat=]
Segmentation fault (core dumped)
exit status 139
```

- the build **succeeds** (exit status 0): only warnings, and only because GCC knows printf's format rules
- at run time `%s` reads the int 42 as a pointer and the program crashes (139 = killed by SIGSEGV)
- the goal of this video: a `log(fmt, args...)` where this mistake is a **compile error**

---

## Parameter packs, and what is deduced

```cpp basics.cpp
// cpp20: what a parameter pack is, and what the compiler deduces for it.
#include <cstdio>
#include <string>

template <class... Ts>              // Ts: a template parameter pack (types)
void show(Ts&&... args) {           // args: a function parameter pack (values)
    std::printf("%zu args: %s\n", sizeof...(args), __PRETTY_FUNCTION__);
}

int main() {
    int n = 7;
    const std::string s = "hi";
    show();
    show(42);
    show(n, 3.5, "abc");
    show(s, 'x', nullptr);
}
```

```sh
$CXX basics.cpp -o basics && ./basics
```

```output
0 args: void show(Ts&& ...) [with Ts = {}]
1 args: void show(Ts&& ...) [with Ts = {int}]
3 args: void show(Ts&& ...) [with Ts = {int&, double, const char (&)[4]}]
3 args: void show(Ts&& ...) [with Ts = {const std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> >&, char, std::nullptr_t}]
```

- `class... Ts` is a pack of types, `Ts&&... args` a pack of values; `sizeof...(args)` counts them
- a pack can be **empty**: `Ts = {}`
- with `Ts&&`, lvalues deduce as references (`int&`, `const std::string&`), the prvalues `42` and `3.5` as plain types
- the string literal `"abc"` stays an array: `const char (&)[4]`

---

## Expansion patterns: where the ... goes

A pattern followed by `...` is repeated once per element of the pack.

```cpp expand.cpp
// cpp20: where the ... goes decides what is repeated.
#include <cstdio>

int sq(int x) { return x * x; }
template <class... Ts> int count(Ts...) { return sizeof...(Ts); }
template <class... Ts> int add(Ts... xs) { return (0 + ... + xs); }

int say(int x) { std::printf("%d ", x); return x; }
template <class... Ts> void consume(Ts...) {}

template <class... Ts>
void order(Ts... xs) {
    std::printf("function arguments: ");
    consume(say(xs)...);                       // order unspecified
    std::printf("\ncomma fold:         ");
    (say(xs), ...);                            // left to right, guaranteed
    std::printf("\nbraced init list:   ");
    int seq[] = {say(xs)...};                  // left to right, guaranteed
    std::printf("\n");
    (void)seq;
}

template <class... Ts>
void demo(Ts... xs) {
    std::printf("add(sq(xs)...)   = %d   // add(sq(1), sq(2), sq(3))\n", add(sq(xs)...));
    std::printf("add(xs * 10 ...) = %d   // add(1*10, 2*10, 3*10)\n", add(xs * 10 ...));
    std::printf("count(xs..., xs...) = %d\n", count(xs..., xs...));
    int arr[] = {xs...};                       // expand into an initializer list
    std::printf("arr has %zu elements, last %d\n", sizeof arr / sizeof arr[0], arr[2]);
}

int main() {
    demo(1, 2, 3);
    order(1, 2, 3);
}
```

---

## Run the patterns

```sh
$CXX expand.cpp -o expand && ./expand
```

```output
add(sq(xs)...)   = 14   // add(sq(1), sq(2), sq(3))
add(xs * 10 ...) = 60   // add(1*10, 2*10, 3*10)
count(xs..., xs...) = 6
arr has 3 elements, last 3
function arguments: 3 2 1 
comma fold:         1 2 3 
braced init list:   1 2 3 
```

- `sq(xs)...` calls `sq` once per element: 1 + 4 + 9 = 14
- `xs * 10 ...` repeats the whole expression (the space before `...` keeps `10...` from being read as a number)
- `xs..., xs...` expands the pack twice: 6 arguments
- G++ evaluated the **function arguments right to left**: `3 2 1`

---

## Argument order: GCC vs Clang

The same `expand.cpp` with clang++ (only the last three lines, the order demo):

```sh
clang++ -std=c++20 -O2 expand.cpp -o expand_clang && ./expand_clang | tail -3
```

```output
function arguments: 1 2 3 
comma fold:         1 2 3 
braced init list:   1 2 3 
```

- Clang printed `1 2 3` for the function arguments, G++ `3 2 1`: both are correct, the order is **unspecified**
- the comma fold and the braced init list printed `1 2 3` with both compilers: their order is **guaranteed**
- side effects that must happen in order: use a comma fold, never a function call

---

## The C++11 way: recursion

Peel off the first argument, recurse on the rest, stop at an empty overload.

```cpp recursive.cpp
// cpp20: the C++11 way to walk a pack: peel off the first argument, recurse.
#include <iostream>

void print() { std::cout << '\n'; }          // base case: empty pack

template <class T, class... Rest>
void print(const T& first, const Rest&... rest) {
    std::cout << first;
    if (sizeof...(rest) > 0) std::cout << ", ";
    print(rest...);                          // one argument fewer
}

int main() {
    print(1, 2.5, "three", 'c');
}
```

```sh
$CXX recursive.cpp -o recursive && ./recursive
g++ -std=c++20 -O0 recursive.cpp -o recursive0 && nm -C recursive0 | grep ' print' | sed 's/^[0-9a-f]* //'
```

```output
1, 2.5, three, c
W void print<char [6], char>(char const (&) [6], char const&)
W void print<char>(char const&)
W void print<double, char [6], char>(double const&, char const (&) [6], char const&)
W void print<int, double, char [6], char>(int const&, double const&, char const (&) [6], char const&)
T print()
```

- one call with 4 arguments left **4 template instantiations** plus the base case in the `-O0` binary
- each step is a new function with one argument fewer: compile time and code size grow with the pack

---

## C++17 fold expressions

```cpp folds.cpp
// cpp20: C++17 fold expressions.
#include <iostream>
#include <type_traits>

template <class... Ts> auto sum(Ts... xs)   { return (xs + ...); }        // unary right fold
template <class... Ts> auto sum0(Ts... xs)  { return (0 + ... + xs); }    // binary left fold
template <class... Ts> auto rsub(Ts... xs)  { return (xs - ...); }        // x1 - (x2 - x3)
template <class... Ts> auto lsub(Ts... xs)  { return (... - xs); }        // (x1 - x2) - x3
template <class... Ts> bool all(Ts... bs)   { return (bs && ...); }       // empty: true
template <class... Ts> bool any(Ts... bs)   { return (bs || ...); }       // empty: false

template <class T, class... Us>
constexpr bool all_same = (std::is_same_v<T, Us> && ...);

template <class... Ts>
void print_all(const Ts&... xs) {
    ((std::cout << xs << ' '), ...);                                       // comma fold
    std::cout << '\n';
}

template <class... Ts>
void print_sep(const Ts&... xs) {
    int i = 0;
    ((std::cout << (i++ ? ", " : "") << xs), ...);
    std::cout << '\n';
}

int main() {
    std::cout << "sum(1, 2, 3, 4)  = " << sum(1, 2, 3, 4) << '\n';
    std::cout << "sum(1, 2.5)      = " << sum(1, 2.5) << '\n';
    std::cout << "sum0()           = " << sum0() << '\n';
    std::cout << "rsub(1, 2, 3)    = " << rsub(1, 2, 3) << "   // 1 - (2 - 3)\n";
    std::cout << "lsub(1, 2, 3)    = " << lsub(1, 2, 3) << "  // (1 - 2) - 3\n";
    std::cout << "all() = " << all() << ", any() = " << any() << '\n';
    std::cout << "all_same<int, int, int>  = " << all_same<int, int, int> << '\n';
    std::cout << "all_same<int, int, long> = " << all_same<int, int, long> << '\n';
    print_all(1, "two", 3.0, 'c');
    print_sep(1, "two", 3.0, 'c');
}
```

---

## Folds: run it

```sh
$CXX folds.cpp -o folds && ./folds
```

```output
sum(1, 2, 3, 4)  = 10
sum(1, 2.5)      = 3.5
sum0()           = 0
rsub(1, 2, 3)    = 2   // 1 - (2 - 3)
lsub(1, 2, 3)    = -4  // (1 - 2) - 3
all() = 1, any() = 0
all_same<int, int, int>  = 1
all_same<int, int, long> = 0
1 two 3 c 
1, two, 3, c
```

- `(xs op ...)` is a right fold, `(... op xs)` a left fold: for `-` they give 2 and -4
- `(0 + ... + xs)` is a **binary** fold: the initial value makes `sum0()` legal
- empty `&&` gives `true`, empty `||` gives `false`
- a **comma fold** runs a whole statement per element, in order: no recursion needed

---

## Two compile errors: empty pack, missing ...

```cpp empty_bad.cpp
// cpp20: a unary fold over + has no value for an empty pack. Does not compile.
template <class... Ts> auto sum(Ts... xs) { return (xs + ...); }

int main() { return sum(); }
```

```cpp noexpand_bad.cpp
// cpp20: using a pack without expanding it. Does not compile.
#include <cstdio>

void take(int, int) {}

template <class... Ts>
void f(Ts... xs) {
    take(xs);            // forgot the ...
}

int main() { f(1, 2); }
```

```sh
$CXX -c empty_bad.cpp > out/empty_bad.txt 2>&1; echo "exit status $?"
grep -E 'error' out/empty_bad.txt
$CXX -c noexpand_bad.cpp > out/noexpand_bad.txt 2>&1; echo "exit status $?"
grep -E 'error|note' out/noexpand_bad.txt | head -3
```

```output
exit status 1
empty_bad.cpp:2:58: error: fold of empty expansion over operator+
exit status 1
noexpand_bad.cpp:8:9: error: parameter packs not expanded with ‘...’:
noexpand_bad.cpp:8:9: note:         ‘xs’
```

- a **unary** fold over `+` has no value for an empty pack; only `&&`, `||` and `,` accept one
- fix: a binary fold with an initial value, `(0 + ... + xs)`
- a pack must always be expanded with `...`; using `xs` alone is an error

---

## A type-safe log: log.hpp

```cpp log.hpp
// cpp20: a type-safe log(fmt, args...). The number of {} holes is checked at
// compile time, and every argument must be printable with operator<<.
#pragma once
#include <cstddef>
#include <iostream>
#include <string_view>
#include <type_traits>

namespace tl {

consteval std::size_t count_holes(std::string_view s) {
    std::size_t n = 0;
    for (std::size_t i = 0; i + 1 < s.size(); ++i)
        if (s[i] == '{' && s[i + 1] == '}') { ++n; ++i; }
    return n;
}

template <class... Ts>
struct fmt {
    std::string_view s;
    consteval fmt(const char* str) : s(str) {
        if (count_holes(s) != sizeof...(Ts))
            throw "log: number of {} does not match number of arguments";
    }
};

template <class T>
concept Printable = requires(std::ostream& os, const T& v) { os << v; };

template <Printable... Ts>
void log(fmt<std::type_identity_t<Ts>...> f, const Ts&... args) {
    std::size_t pos = 0;
    [[maybe_unused]] auto one = [&](const auto& a) {   // text up to the next {}, then a
        std::size_t hole = f.s.find("{}", pos);
        std::cout << f.s.substr(pos, hole - pos) << a;
        pos = hole + 2;
    };
    (one(args), ...);                            // fold over the comma operator
    std::cout << f.s.substr(pos) << '\n';
}

}  // namespace tl
```

- `fmt<Ts...>` has a **consteval** constructor: it counts the `{}` holes at compile time and throws if they do not match `sizeof...(Ts)`
- `std::type_identity_t` blocks deduction from the string: `Ts` comes from the arguments only
- `Printable... Ts` constrains every type; the body is one **comma fold** over a lambda

---

## Using the log

```cpp log.cpp
// cpp20: using the type-safe log.
#include <string>
#include "log.hpp"

struct Point { int x, y; };
std::ostream& operator<<(std::ostream& os, const Point& p) {
    return os << '(' << p.x << ", " << p.y << ')';
}

int main() {
    tl::log("starting");
    tl::log("x = {}, name = {}", 42, "Ada");
    tl::log("pi is about {}, and {} is a char", 3.14159, 'c');
    tl::log("user {} moved to {}", std::string("root"), Point{3, 4});
}
```

```sh
$CXX log.cpp -o log && ./log
```

```output
starting
x = 42, name = Ada
pi is about 3.14159, and c is a char
user root moved to (3, 4)
```

- every argument is printed with its own `operator<<`, chosen at compile time, including the user type `Point`
- no format letters like `%d`: the types come from the pack

---

## One instantiation per list of types

Build without optimization and list the `log` functions (std::string's long name is shortened by `sed`, the lambda instances are only counted):

```sh
g++ -std=c++20 -O0 log.cpp -o log0 && nm -C log0 > out/log0_nm.txt
STR='std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> >'
grep ' tl::log<' out/log0_nm.txt | grep -v lambda | sed "s/^[0-9a-f]* //; s/$STR/std::string/g; s/(tl::fmt<.*>, /(fmt<...>, /"
echo "lambda instances: $(grep -c 'tl::log<.*lambda' out/log0_nm.txt)"
```

```output
W void tl::log<>(tl::fmt<>)
W void tl::log<std::string, Point>(fmt<...>, std::string const&, Point const&)
W void tl::log<double, char>(fmt<...>, double const&, char const&)
W void tl::log<int, char [4]>(fmt<...>, int const&, char const (&) [4])
lambda instances: 6
```

- four calls, four distinct type lists, four instantiations of `log`
- 6 lambda instances: one per argument type in each call (2 + 2 + 2)

---

## The mistakes are now compile errors

```cpp log_bad1.cpp
// cpp20: two holes, one argument. Must not compile.
#include "log.hpp"

int main() {
    tl::log("x = {}, y = {}", 1);
}
```

```cpp log_bad2.cpp
// cpp20: an argument with no operator<<. Must not compile.
#include "log.hpp"

struct Secret { int key; };

int main() {
    tl::log("value {}", Secret{7});
}
```

```sh
$CXX -c log_bad1.cpp > out/log_bad1.txt 2>&1; echo "exit status $?"
grep -E 'error|throw' out/log_bad1.txt
$CXX -c log_bad2.cpp > out/log_bad2.txt 2>&1; echo "exit status $?"
grep -E 'error|note' out/log_bad2.txt | head -8
```

```output
exit status 1
log.hpp:23:13: error: expression ‘<throw-expression>’ is not a constant expression
   23 |             throw "log: number of {} does not match number of arguments";
exit status 1
log_bad2.cpp:7:12: error: no matching function for call to ‘log(const char [9], Secret)’
log.hpp:31:6: note: candidate: ‘template<class ... Ts>  requires (... && Printable<Ts>) void tl::log(fmt<typename std::type_identity<Ts>::type ...>, const Ts& ...)’
log.hpp:31:6: note:   template argument deduction/substitution failed:
log.hpp:31:6: note: constraints not satisfied
log.hpp:30:24: note: the expression ‘(... && Printable<Ts>) [with Ts = {Secret}]’ evaluated to ‘false’
```

- two holes, one argument: the consteval constructor hits the `throw`, and GCC shows our own message
- `Secret` has no `operator<<`: the constraint fails
- GCC spells `Printable... Ts` as `(... && Printable<Ts>)`: the shorthand **is** a fold expression

---

## std::format does the same check

```cpp format_bad.cpp
// cpp20: std::format (C++20) checks its format string at compile time too.
#include <format>

int main() {
    auto s = std::format("x = {}, y = {}", 1);
    return s.size() > 0;
}
```

```sh
$CXX -c format_bad.cpp > out/format_bad.txt 2>&1; echo "exit status $?"
grep -E 'error|expansion of .std::basic_format_string' out/format_bad.txt | head -4
grep -n -B2 -A6 'basic_format_string(const _Tp& __s)' /usr/include/c++/13/format
grep -n -A1 'using format_string =' /usr/include/c++/13/format
```

```output
exit status 1
format_bad.cpp:5:25:   in ‘constexpr’ expansion of ‘std::basic_format_string<char, int>("x = {}, y = {}")’
/usr/include/c++/13/format:232:56: error: call to non-‘constexpr’ function ‘void std::__format::__invalid_arg_id_in_format_string()’
116-	requires convertible_to<const _Tp&, basic_string_view<_CharT>>
117-	consteval
118:	basic_format_string(const _Tp& __s);
119-
120-      [[__gnu__::__always_inline__]]
121-      constexpr basic_string_view<_CharT>
122-      get() const noexcept
123-      { return _M_str; }
124-
--
3744-      consteval
3745-      basic_format_string<_CharT, _Args...>::
3746:      basic_format_string(const _Tp& __s)
3747-      : _M_str(__s)
3748-      {
3749-	__format::_Checking_scanner<_CharT, remove_cvref_t<_Args>...>
3750-	  __scanner(_M_str);
3751-	__scanner._M_scan();
3752-      }
130:    using format_string = basic_format_string<char, type_identity_t<_Args>...>;
131-
```

- the same mistake fails inside `basic_format_string<char, int>`, whose constructor is **consteval**
- it runs a `_Checking_scanner` templated on the argument types over the string
- `format_string` uses `type_identity_t<_Args>...`, the same trick as our `fmt` (line numbers are from libstdc++ 13)

---

## Packs in the standard library

```sh
grep -n -B2 -A1 'make_unique(_Args&&... __args)' /usr/include/c++/13/bits/unique_ptr.h | head -4
grep -n -A12 'emplace_back(_Args&&... __args)' /usr/include/c++/13/bits/vector.tcc | grep -n 'forward' | head -2
```

```output
1067-    _GLIBCXX23_CONSTEXPR
1068-    inline __detail::__unique_ptr_t<_Tp>
1069:    make_unique(_Args&&... __args)
1070-    { return unique_ptr<_Tp>(new _Tp(std::forward<_Args>(__args)...)); }
7:118-				     std::forward<_Args>(__args)...);
12:123-	  _M_realloc_insert(end(), std::forward<_Args>(__args)...);
```

- `std::forward<_Args>(__args)...` is one pattern with **two packs** expanded in lockstep: types and values
- `emplace_back` forwards the pack to construct in place, or to the reallocation path

---

## Cheat sheet

- `class... Ts` declares a pack of types, `Ts... args` a pack of values; `sizeof...(args)` counts them
- `pattern...` repeats the pattern once per element; where the `...` goes decides what is repeated
- C++17 folds: `(xs op ...)`, `(... op xs)`, `(init op ... op xs)`; they replace C++11 recursion
- only `&&`, `||` and `,` folds accept an empty pack; otherwise give an initial value
- function arguments have **no guaranteed order**; comma folds and braced lists do
- a consteval constructor plus `std::type_identity_t` checks a format string at compile time
- in real code use `std::format` (or C++23 `std::print`), not C varargs
- forward packs with `std::forward<Args>(args)...`

Next in the C++ track: how exceptions work, from `throw` to the unwinding tables.
