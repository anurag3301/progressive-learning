<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ and clang++ with C++20 (these outputs are from **g++ 13.3** and **clang 18.1** on Ubuntu 24.04, with libstdc++ 13).

```sh
g++ --version | head -1
clang++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
Ubuntu clang version 18.1.3 (1ubuntu1)
```

Put all files in one folder. Every program includes `checksum.hpp` from the next slide; the broken builds save their errors under `out/`.

---

## One checksum, written three ways

Adler-32 (RFC 1950): unconstrained, with `enable_if` (SFINAE), and with a C++20 concept.

```cpp checksum.hpp
// cpp19: one checksum (Adler-32, RFC 1950), written three ways.
#pragma once
#include <concepts>
#include <cstddef>
#include <cstdint>
#include <ranges>
#include <type_traits>

// 1. unconstrained: accepts anything, complains (if at all) deep inside the body
template <class R>
std::uint32_t checksum_any(const R& r) {
    std::uint32_t a = 1, b = 0;
    for (auto x : r) {
        a = (a + static_cast<unsigned char>(x)) % 65521;
        b = (b + a) % 65521;
    }
    return b << 16 | a;
}

// 2. before C++20: SFINAE with enable_if
template <class R,
          class V = std::remove_cvref_t<decltype(*std::begin(std::declval<const R&>()))>,
          std::enable_if_t<sizeof(V) == 1 && (std::is_integral_v<V> || std::is_same_v<V, std::byte>), int> = 0>
std::uint32_t checksum_sfinae(const R& r) {
    return checksum_any(r);
}

// 3. C++20: name the requirement
template <class T>
concept Byte = (std::integral<T> && sizeof(T) == 1) || std::same_as<T, std::byte>;

template <class R>
concept ByteRange = std::ranges::input_range<R> && Byte<std::ranges::range_value_t<R>>;

template <ByteRange R>
std::uint32_t checksum(const R& r) {
    return checksum_any(r);
}
```

---

## The constrained version on good types

```cpp good.cpp
// cpp19: the constrained checksum on the types it should accept, and which
// types satisfy the concepts.
#include <array>
#include <cstdio>
#include <list>
#include <string>
#include <string_view>
#include <vector>

#include "checksum.hpp"

int main() {
    std::string s = "Wikipedia";
    std::vector<std::byte> v;
    for (char c : s) v.push_back(std::byte(c));
    std::array<std::uint8_t, 9> a{'W', 'i', 'k', 'i', 'p', 'e', 'd', 'i', 'a'};
    std::list<char> l(s.begin(), s.end());

    std::printf("string           %08x\n", checksum(s));
    std::printf("vector<byte>     %08x\n", checksum(v));
    std::printf("array<uint8_t>   %08x\n", checksum(a));
    std::printf("list<char>       %08x\n", checksum(l));
    std::printf("string_view      %08x\n", checksum(std::string_view("Wikipedia")));
    std::printf("\"Wikipedia\"      %08x   <- a char[10]: the '\\0' counts too\n", checksum("Wikipedia"));

    std::vector<int> wide{'W', 'i', 'k', 'i', 'p', 'e', 'd', 'i', 'a' + 256};
    std::printf("checksum_any(vector<int>) %08x   <- accepted, 'a'+256 silently truncated\n",
                checksum_any(wide));

    std::printf("ByteRange<std::string>          %d\n", ByteRange<std::string>);
    std::printf("ByteRange<std::vector<int>>     %d\n", ByteRange<std::vector<int>>);
    std::printf("ByteRange<std::list<char>>      %d\n", ByteRange<std::list<char>>);
    std::printf("ByteRange<int>                  %d\n", ByteRange<int>);
    std::printf("Byte<bool>                      %d\n", Byte<bool>);
}
```

---

## Run it

```sh
g++ -std=c++20 -O2 -Wall -Wextra good.cpp -o good && ./good
```

```output
string           11e60398
vector<byte>     11e60398
array<uint8_t>   11e60398
list<char>       11e60398
string_view      11e60398
"Wikipedia"      157e0398   <- a char[10]: the '\0' counts too
checksum_any(vector<int>) 11e60398   <- accepted, 'a'+256 silently truncated
ByteRange<std::string>          1
ByteRange<std::vector<int>>     0
ByteRange<std::list<char>>      1
ByteRange<int>                  0
Byte<bool>                      1
```

- every byte range gives `11e60398`, the Adler-32 of "Wikipedia"; `list<char>` works because only an input range is required
- the string literal is a `char[10]`: its `'\0'` is summed too, so `157e0398`
- `checksum_any` silently accepts a `vector<int>` and truncates `'a'+256`, with all warnings on
- a concept applied to a type is a `bool`; note **`Byte<bool>` is 1**: `bool` is a 1-byte integral type

---

## One mistake, three versions, two compilers

```cpp bad.cpp
// cpp19: the same mistake against all three versions. Build with -DWHICH=1, 2 or 3.
#include <list>
#include <string>

#include "checksum.hpp"

int main() {
    std::list<std::string> names{"alice", "bob"};   // a range, but not of bytes
#if WHICH == 1
    return checksum_any(names);
#elif WHICH == 2
    return checksum_sfinae(names);
#else
    return checksum(names);
#endif
}
```

```sh
mkdir -p out
for w in 1 2 3; do
    g++ -std=c++20 -c -DWHICH=$w bad.cpp -o /dev/null > out/gcc_$w.txt 2>&1
    clang++ -std=c++20 -c -DWHICH=$w bad.cpp -o /dev/null > out/clang_$w.txt 2>&1
done
wc -l out/gcc_?.txt out/clang_?.txt
```

```output
   6 out/gcc_1.txt
  12 out/gcc_2.txt
  18 out/gcc_3.txt
  11 out/clang_1.txt
   7 out/clang_2.txt
  28 out/clang_3.txt
  82 total
```

Line counts of each error: 1 = unconstrained, 2 = `enable_if`, 3 = concept. Shorter is not the point; the next slides compare what they say.

---

## Unconstrained and SFINAE: the errors

```sh
grep -n 'error' out/gcc_1.txt | head -5
grep -n 'error\|note' out/gcc_2.txt | head -12
```

```output
4:checksum.hpp:14:18: error: invalid ‘static_cast’ from type ‘std::__cxx11::basic_string<char>’ to type ‘unsigned char’
2:bad.cpp:12:27: error: no matching function for call to ‘checksum_sfinae(std::__cxx11::list<std::__cxx11::basic_string<char> >&)’
6:checksum.hpp:24:15: note: candidate: ‘template<class R, class V, typename std::enable_if<((sizeof (V) == 1) && (is_integral_v<V> || is_same_v<V, std::byte>)), int>::type <anonymous> > uint32_t checksum_sfinae(const R&)’
9:checksum.hpp:24:15: note:   template argument deduction/substitution failed:
10:checksum.hpp:23:110: error: no type named ‘type’ in ‘struct std::enable_if<false, int>’
```

- unconstrained: the error is **inside** `checksum.hpp` line 14, an invalid `static_cast`; the caller must read the implementation
- SFINAE: the error is at the call, but the reason is only `enable_if<false, int>`, not which part failed

---

## The concept version: GCC

```sh
grep -n 'error\|note: the\|note:   the\|evaluated to\|not satisf\|required for\|candidate' out/gcc_3.txt | head -20
```

```output
2:bad.cpp:14:20: error: no matching function for call to ‘checksum(std::__cxx11::list<std::__cxx11::basic_string<char> >&)’
6:checksum.hpp:36:15: note: candidate: ‘template<class R>  requires  ByteRange<R> uint32_t checksum(const R&)’
10:checksum.hpp:36:15: note: constraints not satisfied
13:checksum.hpp:30:9:   required for the satisfaction of ‘Byte<std::ranges::range_value_t<_Range> >’ [with R = std::__cxx11::list<std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> >, std::allocator<std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> > > >]
14:checksum.hpp:33:9:   required for the satisfaction of ‘ByteRange<R>’ [with R = std::__cxx11::list<std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> >, std::allocator<std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> > > >]
```

- the error is at the call: `no matching function for call to 'checksum'`
- then **constraints not satisfied**, and the path through the concepts: `Byte` inside `ByteRange`
- every line talks about the requirement, not the implementation

---

## The concept version: Clang

```sh
grep -n 'error\|note' out/clang_3.txt | head -12
```

```output
1:bad.cpp:14:12: error: no matching function for call to 'checksum'
4:./checksum.hpp:36:15: note: candidate template ignored: constraints not satisfied [with R = std::list<std::string>]
7:./checksum.hpp:35:11: note: because 'std::list<std::basic_string<char>>' does not satisfy 'ByteRange'
10:./checksum.hpp:33:52: note: because 'std::ranges::range_value_t<list<basic_string<char, char_traits<char>, allocator<char>>, allocator<basic_string<char, char_traits<char>, allocator<char>>>>>' (aka 'std::basic_string<char>') does not satisfy 'Byte'
13:./checksum.hpp:30:17: note: because 'std::basic_string<char>' does not satisfy 'integral'
16:/usr/bin/../lib/gcc/x86_64-linux-gnu/13/../../../../include/c++/13/concepts:100:24: note: because 'is_integral_v<std::basic_string<char> >' evaluated to false
19:./checksum.hpp:30:56: note: and 'std::same_as<std::basic_string<char>, std::byte>' evaluated to false
22:/usr/bin/../lib/gcc/x86_64-linux-gnu/13/../../../../include/c++/13/concepts:63:9: note: because '__detail::__same_as<std::basic_string<char>, std::byte>' evaluated to false
25:/usr/bin/../lib/gcc/x86_64-linux-gnu/13/../../../../include/c++/13/concepts:57:27: note: because 'std::is_same_v<std::basic_string<char>, std::byte>' evaluated to false
28:1 error generated.
```

A chain of "because": the list is not a `ByteRange`, because `std::string` is not a `Byte`, because it is not `integral` and not `same_as<std::byte>`, down to libstdc++'s own definitions.

---

## Overloading on constraints, and requires expressions

```cpp overload.cpp
// cpp19: overloading on constraints. The more constrained overload wins when
// its constraints subsume the other's. Plus a requires expression.
#include <cstdio>
#include <list>
#include <string>
#include <vector>

#include "checksum.hpp"

template <ByteRange R>
const char* which(const R&) { return "ByteRange: one element at a time"; }

template <ByteRange R>
    requires std::ranges::contiguous_range<R>
const char* which(const R&) { return "ByteRange && contiguous: data() and size()"; }

// a requires expression: a compile-time "does this code compile?" check
template <class T>
concept Sized = requires(const T& t) {
    t.size();                                       // simple requirement
    { t.size() } -> std::convertible_to<std::size_t>; // compound requirement
    typename T::value_type;                         // type requirement
};

template <class T>
void describe(const T& t) {
    if constexpr (requires { t.data(); })
        std::printf("  has data(): contiguous storage\n");
    else
        std::printf("  no data()\n");
}

int main() {
    std::string s = "Wikipedia";
    std::list<char> l(s.begin(), s.end());
    std::vector<unsigned char> v(s.begin(), s.end());
    std::printf("string        -> %s\n", which(s));
    std::printf("vector<uchar> -> %s\n", which(v));
    std::printf("list<char>    -> %s\n", which(l));
    std::printf("Sized<std::list<char>> %d, Sized<int> %d\n", Sized<std::list<char>>, Sized<int>);
    std::printf("describe(string):\n");
    describe(s);
    std::printf("describe(list<char>):\n");
    describe(l);
}
```

---

## Run it

```sh
g++ -std=c++20 -O2 -Wall -Wextra overload.cpp -o overload && ./overload
```

```output
string        -> ByteRange && contiguous: data() and size()
vector<uchar> -> ByteRange && contiguous: data() and size()
list<char>    -> ByteRange: one element at a time
Sized<std::list<char>> 1, Sized<int> 0
describe(string):
  has data(): contiguous storage
describe(list<char>):
  no data()
```

- `string` and `vector<uchar>` match both `which` overloads; the one with `ByteRange && contiguous_range` **subsumes** the other and wins
- `list<char>` is not contiguous, so only the first is viable
- `Sized` is a requires expression: simple, compound and type requirements, all checked at compile time
- `if constexpr (requires { t.data(); })` picks the branch per type

---

## The subsumption trap

```cpp ambig.cpp
// cpp19: the subsumption trap. The same condition written twice as a plain
// expression is two different atomic constraints, so neither overload is more
// constrained, and the call is ambiguous.
#include <ranges>
#include <string>

template <class R>
    requires (sizeof(std::ranges::range_value_t<R>) == 1)
int f(const R&) { return 1; }

template <class R>
    requires (sizeof(std::ranges::range_value_t<R>) == 1) && std::ranges::contiguous_range<R>
int f(const R&) { return 2; }

int main() { return f(std::string("x")); }
```

```sh
g++ -std=c++20 -c ambig.cpp -o /dev/null > out/ambig.txt 2>&1
grep -n 'error\|note: cand' out/ambig.txt | head -6
```

```output
2:ambig.cpp:15:22: error: call of overloaded ‘f(std::string)’ is ambiguous
5:ambig.cpp:9:5: note: candidate: ‘int f(const R&) [with R = std::__cxx11::basic_string<char>]’
8:ambig.cpp:13:5: note: candidate: ‘int f(const R&) [with R = std::__cxx11::basic_string<char>]’
```

The same `sizeof(...) == 1` written twice is two **different** atomic constraints, so neither overload is more constrained. Fix: name it in a concept and use that concept in both.

---

## std::sort vs std::ranges::sort on a list

```cpp sort_bad.cpp
// cpp19: the classic. std::sort needs random-access iterators; a list has
// bidirectional ones. -DWHICH=1: std::sort (unconstrained), 2: std::ranges::sort.
#include <algorithm>
#include <list>

int main() {
    std::list<int> l{3, 1, 2};
#if WHICH == 1
    std::sort(l.begin(), l.end());
#else
    std::ranges::sort(l);
#endif
}
```

```sh
for w in 1 2; do
    g++ -std=c++20 -c -DWHICH=$w sort_bad.cpp -o /dev/null > out/sort_$w.txt 2>&1
done
wc -l out/sort_1.txt out/sort_2.txt
grep -n 'error' out/sort_1.txt | head -3
grep -n 'error\|note: the\|satisf\|evaluated' out/sort_2.txt | head -12
```

```output
  24 out/sort_1.txt
  30 out/sort_2.txt
  54 total
6:/usr/include/c++/13/bits/stl_algo.h:1948:50: error: no match for ‘operator-’ (operand types are ‘std::_List_iterator<int>’ and ‘std::_List_iterator<int>’)
2:sort_bad.cpp:11:22: error: no match for call to ‘(const std::ranges::__sort_fn) (std::__cxx11::list<int>&)’
18:/usr/include/c++/13/bits/ranges_algo.h:1794:7: note: constraints not satisfied
25:/usr/include/c++/13/concepts:67:13:   required for the satisfaction of ‘derived_from<typename std::__detail::__iter_concept_impl<_Iter>::type, std::random_access_iterator_tag>’ [with _Iter = std::_List_iterator<int>]
26:/usr/include/c++/13/bits/iterator_concepts.h:682:13:   required for the satisfaction of ‘random_access_iterator<decltype (std::ranges::__cust_access::__begin(declval<_Container&>()))>’ [with _Tp = std::__cxx11::list<int, std::allocator<int> >&]
27:/usr/include/c++/13/bits/ranges_base.h:604:13:   required for the satisfaction of ‘random_access_range<_Range>’ [with _Range = std::__cxx11::list<int, std::allocator<int> >&]
```

- `std::sort` (unconstrained) fails inside `stl_algo.h`: no `operator-` for list iterators
- `std::ranges::sort` fails at our line 11, and the chain ends at **`random_access_range`**
- about the same length; the difference is the vocabulary

---

## How libstdc++ spells two concepts

```sh
grep -n -A3 'concept integral\|concept same_as\|concept __same_as' /usr/include/c++/13/concepts | head -20
```

```output
57:      concept __same_as = std::is_same_v<_Tp, _Up>;
58-  } // namespace __detail
59-
60:  /// [concept.same], concept same_as
61-  template<typename _Tp, typename _Up>
62:    concept same_as
63-      = __detail::__same_as<_Tp, _Up> && __detail::__same_as<_Up, _Tp>;
64-
65-  /// [concept.derived], concept derived_from
--
100:    concept integral = is_integral_v<_Tp>;
101-
102-  template<typename _Tp>
103-    concept signed_integral = integral<_Tp> && is_signed_v<_Tp>;
```

- `integral` simply wraps the trait `is_integral_v`
- `same_as` checks `is_same` **both ways**, so `same_as<T, U>` and `same_as<U, T>` subsume each other

---

## Cheat sheet

- an unconstrained template accepts any type its body compiles with, and errors point into its implementation
- a **concept** is a named compile-time predicate: `template <class T> concept C = ...;`
- four spellings: `template <C T>`, `requires C<T>` after the template head, a trailing `requires`, or `C auto` parameters
- `requires (...) { ... }` tests whether expressions and types are valid
- the more constrained overload wins only if it **subsumes** the other: share **named** concepts
- test concepts with `static_assert` for types that must pass and must fail (`Byte<bool>` was a surprise)
- concepts check syntax, not meaning, and do not check the template's own body
- prefer the standard ones: `same_as`, `integral`, `convertible_to`, the `std::ranges` concepts

Next: **cpp20**, variadic templates and fold expressions.
