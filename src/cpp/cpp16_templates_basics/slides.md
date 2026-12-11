<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell on x86-64 with g++ (C++20), binutils (`nm`, `readelf`) and, for one line, clang++. These outputs are from **g++ 13.3** and **clang 18.1** on Ubuntu 24.04.

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Several programs on the next slides **fail to compile on purpose**: the error is the lesson.

---

## A function template and a class template

```cpp inst.cpp
// cpp16: a function template and a class template, used with a few types.
// Built with -O0 so every instantiation stays visible as a symbol for nm.
#include <cstdio>
#include <string>

template <typename T>
T max_of(T a, T b) {
    return a < b ? b : a;
}

template <typename T>
struct Box {
    T value;
    T get() const { return value; }
    void set(T v) { value = v; }
    void twice() { value = value + value; }   // never called below
};

template <std::size_t N>
struct Buf {
    char data[N];
};

int main() {
    int i = max_of(3, 7);                     // T = int
    double d = max_of(2.5, 1.5);              // T = double
    std::string s = max_of(std::string("pear"), std::string("apple"));
    Box<int> bi{41};
    bi.set(bi.get() + 1);
    Box<std::string> bs{"box"};
    std::printf("%d %.1f %s %d %s\n", i, d, s.c_str(), bi.get(), bs.get().c_str());
    std::printf("sizeof(Buf<16>) = %zu, sizeof(Buf<100>) = %zu\n", sizeof(Buf<16>), sizeof(Buf<100>));
}
```

---

## Every instantiation is a symbol

```sh
g++ -std=c++20 -O0 -c inst.cpp -o inst.o
nm -C inst.o | grep ' W ' | grep -E 'max_of|Box' | sort -k3
nm inst.o | grep max_of
g++ -std=c++20 -O0 inst.o -o inst && ./inst
```

```output
0000000000000000 W Box<int>::get() const
0000000000000000 W Box<int>::set(int)
0000000000000000 W Box<std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> > >::get() const
0000000000000000 W Box<std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> > >::~Box()
0000000000000000 W Box<std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> > >::~Box()
0000000000000000 W double max_of<double>(double, double)
0000000000000000 W int max_of<int>(int, int)
0000000000000000 W std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> > max_of<std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> > >(std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> >, std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> >)
0000000000000000 W _Z6max_ofINSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEEET_S6_S6_
0000000000000000 W _Z6max_ofIdET_S0_S0_
0000000000000000 W _Z6max_ofIiET_S0_S0_
7 2.5 pear 42 box
sizeof(Buf<16>) = 16, sizeof(Buf<100>) = 100
```

- one function per type used: `max_of<int>`, `max_of<double>`, `max_of<std::string>`
- `Box<int>` and `Box<std::string>` are unrelated classes; only the members **used** exist (`twice` is missing)
- `W` = **weak** symbol; the mangled names encode the template arguments (`IiE` = `<int>`, `IdE` = `<double>`)
- `Buf<16>` and `Buf<100>`: a value can be a template argument too

---

## At -O2 the small ones are inlined

```sh
g++ -std=c++20 -O2 -c inst.cpp -o inst.o && nm -C inst.o | grep -E 'max_of|Box' | cut -c1-90
```

```output
0000000000000000 W std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator
```

Only the `std::string` version of `max_of` is left (the line is cut at 90 characters by `cut`). The `int` and `double` versions were inlined into `main`, and so were the `Box` members.

---

## Members are instantiated only when used

```cpp lazy.cpp
// cpp16: members of a class template are instantiated only when used.
// NoPlus has no operator+, so Box<NoPlus>::twice() cannot compile, but nobody
// calls it unless -DCALL_TWICE is given.
template <typename T>
struct Box {
    T value;
    T get() const { return value; }
    void twice() { value = value + value; }
};

struct NoPlus { int n; };

int main() {
    Box<NoPlus> b{{5}};
#ifdef CALL_TWICE
    b.twice();
#endif
    return b.get().n == 5 ? 0 : 1;
}
```

```sh
g++ -std=c++20 lazy.cpp -o lazy && ./lazy && echo "lazy: compiled and ran"
g++ -std=c++20 -DCALL_TWICE lazy.cpp -o lazy 2>&1 | grep -E 'In instantiation|error|required from' | head -4
```

```output
lazy: compiled and ran
lazy.cpp: In instantiation of ‘void Box<T>::twice() [with T = NoPlus]’:
lazy.cpp:16:12:   required from here
lazy.cpp:8:34: error: no match for ‘operator+’ (operand types are ‘NoPlus’ and ‘NoPlus’)
```

- `Box<NoPlus>` is fine as long as nobody calls `twice()`
- calling it instantiates the body, and only then is the missing `operator+` an error

---

## The same instantiation in two files

```cpp maxof.h
// cpp16: a template defined in a header, included by two translation units.
#pragma once

template <typename T>
T max_of(T a, T b) {
    return a < b ? b : a;
}
```

```cpp tu_a.cpp
#include "maxof.h"

int from_a(int x) { return max_of(x, 10); }
```

```cpp tu_b.cpp
#include <cstdio>
#include "maxof.h"

#ifdef EXTERN
extern template int max_of<int>(int, int);   // do not instantiate here
#endif

int from_a(int x);

int main() {
    std::printf("%d %d\n", from_a(3), max_of(20, 5));
}
```

---

## Weak COMDAT symbols: the linker keeps one

```sh
g++ -std=c++20 -O0 -c tu_a.cpp && g++ -std=c++20 -O0 -c tu_b.cpp
nm -C tu_a.o | grep max_of
nm -C tu_b.o | grep max_of
g++ tu_a.o tu_b.o -o tu && nm -C tu | grep max_of && ./tu
readelf -SW tu_a.o | grep -E 'group|max_of' | head -3
```

```output
0000000000000000 W int max_of<int>(int, int)
0000000000000000 W int max_of<int>(int, int)
0000000000001169 W int max_of<int>(int, int)
10 20
  [ 1] .group            GROUP           0000000000000000 000040 000008 04     12   5  4
  [ 6] .text._Z6max_ofIiET_S0_S0_ PROGBITS        0000000000000000 000068 000020 00 AXG  0   0  1
```

(trimmed: the third `readelf` line is the flag legend, which also contains the word "group".)

- both objects define `max_of<int>`; weak, so no duplicate-symbol error, and the program has **one** copy
- `readelf`: the function sits in its own section `.text._Z6max_ofIiET_S0_S0_`, in a **group** (flag `G`); the linker keeps the first group with that name

---

## extern template: do not instantiate here

```sh
g++ -std=c++20 -O0 -DEXTERN -c tu_b.cpp && nm -C tu_b.o | grep max_of
```

```output
                 U int max_of<int>(int, int)
```

With `-DEXTERN`, `tu_b.o` only **uses** `max_of<int>` (`U` = undefined); `tu_a.o` provides it. This saves compile time when many files use the same instantiation.

---

## A template defined in a .cpp file

```cpp split.h
// cpp16: the classic mistake: declare the template here, define it in a .cpp.
#pragma once

template <typename T>
T twice(T x);
```

```cpp split.cpp
#include "split.h"

template <typename T>
T twice(T x) {
    return x + x;
}

#ifdef EXPLICIT
template int twice<int>(int);      // explicit instantiation definition
#endif
```

```cpp use_split.cpp
#include <cstdio>
#include "split.h"

int main() {
    std::printf("%d\n", twice(21));
}
```

---

## Undefined reference, and the fix

```sh
g++ -std=c++20 split.cpp use_split.cpp -o split 2>&1 | grep -E 'undefined|error' | head -2
g++ -std=c++20 -c split.cpp && echo "split.o symbols: [$(nm -C split.o)]"
g++ -std=c++20 -DEXPLICIT split.cpp use_split.cpp -o split && ./split
g++ -std=c++20 -DEXPLICIT -c split.cpp && nm -C split.o
```

```output
use_split.cpp:(.text+0xe): undefined reference to `int twice<int>(int)'
collect2: error: ld returned 1 exit status
split.o symbols: []
42
0000000000000000 W int twice<int>(int)
```

- `split.cpp` has the body but never uses it, so it instantiates **nothing**: `split.o` is empty
- `use_split.cpp` sees only the declaration and expects `twice<int>` from somewhere else: link error
- an **explicit instantiation** (`template int twice<int>(int);`) forces it; the usual fix is to put the body in the header

(run.sh also runs `nm -C split.o 2>/dev/null` before the second line; there is no `split.o` yet at that point, so it prints nothing.)

---

## Full and partial specialization

```cpp spec.cpp
// cpp16: primary template, full specialization, partial specialization.
#include <cstdio>

template <typename T>
struct Describe {                          // primary template
    static const char* what() { return "some type"; }
};

template <>
struct Describe<bool> {                    // full (explicit) specialization
    static const char* what() { return "bool, specialized"; }
};

template <typename T>
struct Describe<T*> {                      // partial specialization: any pointer
    static const char* what() { return "a pointer"; }
};

template <typename T>
const char* kind(T) { return "generic"; }

template <>
const char* kind<double>(double) { return "double, specialized"; }

const char* kind(int) { return "plain overload for int"; }   // not a template

int main() {
    std::printf("Describe<int>:    %s\n", Describe<int>::what());
    std::printf("Describe<bool>:   %s\n", Describe<bool>::what());
    std::printf("Describe<char*>:  %s\n", Describe<char*>::what());
    std::printf("Describe<int**>:  %s\n", Describe<int**>::what());
    std::printf("kind('x'):  %s\n", kind('x'));
    std::printf("kind(2.0):  %s\n", kind(2.0));
    std::printf("kind(7):    %s\n", kind(7));
}
```

```sh
g++ -std=c++20 -O2 -Wall spec.cpp -o spec && ./spec
```

```output
Describe<int>:    some type
Describe<bool>:   bool, specialized
Describe<char*>:  a pointer
Describe<int**>:  a pointer
kind('x'):  generic
kind(2.0):  double, specialized
kind(7):    plain overload for int
```

- `Describe<bool>`: the **full** specialization wins; `Describe<T*>`: the **partial** one matches any pointer, even `int**`
- function templates have no partial specialization; `kind(7)` picks the plain non-template **overload** over the template

---

## Deduction must agree

```cpp deduce.cpp
// cpp16: deduction must agree. This file does not compile on purpose.
template <typename T>
T max_of(T a, T b) { return a < b ? b : a; }

int main() {
    return max_of(1, 2.5) > 0;             // T = int or double?
}
```

```sh
g++ -std=c++20 deduce.cpp 2>&1 | grep -E 'error|note' | head -4
```

```output
deduce.cpp:6:18: error: no matching function for call to ‘max_of(int, double)’
deduce.cpp:3:3: note: candidate: ‘template<class T> T max_of(T, T)’
deduce.cpp:3:3: note:   template argument deduction/substitution failed:
deduce.cpp:6:18: note:   deduced conflicting types for parameter ‘T’ (‘int’ and ‘double’)
```

`T` is deduced from each argument separately: `int` from `1`, `double` from `2.5`. They conflict, so there is no match. Write `max_of<double>(1, 2.5)` to choose `T` yourself.

---

## Two-phase lookup

```cpp twophase.cpp
// cpp16: two-phase lookup. Each CASE is a separate error; none of these
// templates is ever instantiated, yet cases 1 and 3 are rejected anyway.
#include <vector>

#if CASE == 1
template <typename T>
void f(T x) {
    helper();                  // non-dependent: looked up now, at the definition
    use(x);                    // dependent: looked up later, at instantiation
}
#endif

#if CASE == 2
template <typename T>
struct Base { void g() {} };

template <typename T>
struct Derived : Base<T> {
    void h() { g(); }          // g lives in a dependent base: not found
};

int main() { Derived<int>().h(); }
#endif

#if CASE == 3
template <typename C>
void first(const C& c) {
    C::const_iterator it = c.begin();   // is C::const_iterator a type?
    (void)it;
}
#endif

#if CASE == 4               // the fixes
template <typename T>
struct Base { void g() {} };

template <typename T>
struct Derived : Base<T> {
    void h() { this->g(); }    // this-> makes the name dependent
};

template <typename C>
void first(const C& c) {
    typename C::const_iterator it = c.begin();
    (void)it;
}

int main() {
    Derived<int>().h();
    first(std::vector<int>{1, 2});
}
#endif

#if CASE != 2 && CASE != 4
int main() {}
#endif
```

---

## Errors before any instantiation

```sh
for c in 1 2 3; do
    echo "--- case $c"
    g++ -std=c++20 -DCASE=$c -c twophase.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -3
done
g++ -std=c++20 -DCASE=4 twophase.cpp -o twophase && ./twophase && echo "case 4 (fixed): compiles and runs"
clang++ -std=c++20 -DCASE=3 -c twophase.cpp -o /dev/null 2>&1 | grep error | head -2
```

```output
--- case 1
twophase.cpp:8:5: error: there are no arguments to ‘helper’ that depend on a template parameter, so a declaration of ‘helper’ must be available [-fpermissive]
twophase.cpp:8:5: note: (if you use ‘-fpermissive’, G++ will accept your code, but allowing the use of an undeclared name is deprecated)
--- case 2
twophase.cpp:19:16: error: there are no arguments to ‘g’ that depend on a template parameter, so a declaration of ‘g’ must be available [-fpermissive]
twophase.cpp:19:16: note: (if you use ‘-fpermissive’, G++ will accept your code, but allowing the use of an undeclared name is deprecated)
--- case 3
twophase.cpp:28:5: error: need ‘typename’ before ‘C::const_iterator’ because ‘C’ is a dependent scope
twophase.cpp:28:22: error: expected ‘;’ before ‘it’
twophase.cpp:29:11: error: ‘it’ was not declared in this scope; did you mean ‘int’?
case 4 (fixed): compiles and runs
twophase.cpp:28:5: error: missing 'typename' prior to dependent type name 'C::const_iterator'
1 error generated.
```

- names that do not depend on `T` are looked up **at the definition**: `helper` must already exist (case 1)
- names from a **dependent base** are not found by plain lookup: write `this->g()` (case 2)
- `C::const_iterator` is assumed to be a value, not a type: write `typename C::const_iterator` (case 3)
- the last two lines are clang 18 reporting case 3 in its own words

---

## Cheat sheet

- a template is a recipe: each set of arguments makes a separate function or class (an **instantiation**)
- only the members you actually use are instantiated
- instantiations are **weak COMDAT** symbols: every file may have one, the linker keeps one
- the compiler needs the **body** where it instantiates: templates live in headers
- an explicit instantiation (`template int f<int>(int);`) forces one; `extern template` suppresses one
- full specialization replaces a template for one argument; partial specialization (classes only) for a pattern
- for functions, prefer overloads to specializations
- all deduced arguments must agree, or specify them: `max_of<double>(1, 2.5)`
- in templates: `this->` for names from dependent bases, `typename` for dependent types

Next: **cpp17**, type deduction.
