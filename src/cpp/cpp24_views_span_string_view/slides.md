## What you need

A Linux shell with g++ (`string_view` is **C++17**, `span` is **C++20**), and clang if you want to see its warning. These outputs are from **g++ 13.3** and **clang 18.1.3** on Ubuntu 24.04.

- put every file from the next slides in one folder
- the address sanitizer comes with g++, there's nothing to install

---

## A window into a string

```cpp look.cpp
// cpp24: a string_view is a pointer and a length. It looks at text that somebody else owns.
#include <iostream>
#include <string>
#include <string_view>

std::string_view first_word(std::string_view text) {
    return text.substr(0, text.find(' '));      // no copy, just a smaller window
}

int main() {
    std::string line = "hello from the other side";
    std::string_view word = first_word(line);

    std::cout << "the word:  " << word << '\n';
    std::cout << "same text? " << std::boolalpha << (word.data() == line.data()) << '\n';
    std::cout << "a view is  " << sizeof(word) << " bytes\n";

    line[0] = 'J';                              // the owner changes the text
    std::cout << "now it is: " << word << '\n';
}
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra look.cpp -o look
./look
```

```output
the word:  hello
same text? true
a view is  16 bytes
now it is: Jello
```

- the view points into `line`, so nothing was copied
- 16 bytes: a pointer and a length, on a 64-bit machine
- when the owner changes the text, the view shows the change
- a `string_view` has no promise of a zero at the end, so don't hand `data()` to a C function like `printf("%s")`

---

## Looking without copying

```cpp copies.cpp
// cpp24: count how often we ask for memory, just to look at some text.
#include <cstdio>
#include <cstdlib>
#include <new>
#include <string>
#include <string_view>

static int allocations = 0;
void* operator new(std::size_t n) {
    ++allocations;
    if (void* p = std::malloc(n)) return p;
    throw std::bad_alloc{};
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

bool is_error_s(const std::string& line)  { return line.find("error") == 0; }
bool is_error_v(std::string_view line)    { return line.find("error") == 0; }

int main() {
    const char* line = "error: the disk is full, please delete something";
    int hits = 0;

    allocations = 0;
    for (int i = 0; i < 1000; ++i) hits += is_error_s(line);
    std::printf("const string&  %4d allocations\n", allocations);

    allocations = 0;
    for (int i = 0; i < 1000; ++i) hits += is_error_v(line);
    std::printf("string_view    %4d allocations\n", allocations);

    return hits == 2000 ? 0 : 1;
}
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra copies.cpp -o copies
./copies
```

```output
const string&  1000 allocations
string_view       0 allocations
```

- our text is a plain `const char*`, so `const std::string&` has to build a string on every call
- a short text would fit inside the string object itself, without an allocation. It would still be copied
- if you already have a `std::string`, both versions are fine

---

## span: a row of anything

```cpp span.cpp
// cpp24: a span is the same idea for any row of things, here ints.
#include <array>
#include <iostream>
#include <span>
#include <vector>

int sum(std::span<const int> numbers) {
    int total = 0;
    for (int n : numbers) total += n;
    return total;
}

int main() {
    int plain[] = {1, 2, 3};
    std::array<int, 3> arr = {10, 20, 30};
    std::vector<int> vec = {1, 2, 3, 4, 5, 6};

    std::cout << "plain array:  " << sum(plain) << '\n';
    std::cout << "std::array:   " << sum(arr) << '\n';
    std::cout << "vector:       " << sum(vec) << '\n';
    std::cout << "middle of it: " << sum(std::span(vec).subspan(2, 2)) << '\n';

    std::span<int> window = std::span(vec).first(2);    // without const, we may write
    window[0] = 100;
    std::cout << "vec[0] is     " << vec[0] << '\n';
}
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra span.cpp -o span
./span
```

```output
plain array:  6
std::array:   60
vector:       21
middle of it: 7
vec[0] is     100
```

- one function takes an array, a `std::array` and a `vector`
- `subspan(2, 2)`: start at index 2, take two
- `span<const int>` only looks, `span<int>` may write
- `numbers[i]` doesn't check the index, just like a vector's `[]`

---

## The owner is gone

```cpp dangle.cpp
// cpp24: the window is still there, but the house behind it is gone.
#include <iostream>
#include <string>
#include <string_view>

std::string make_greeting(const std::string& name) {
    return "a very warm welcome to you, " + name;
}

int main() {
    std::string_view v = make_greeting("Ada");  // the string dies on this line
    std::cout << v << '\n';                     // and here we look at it
}
```

```sh
g++ -std=c++20 -Wall -Wextra dangle.cpp -o dangle
g++ -std=c++20 -g -fsanitize=address dangle.cpp -o dangle_asan
./dangle_asan 2>&1 | grep -E "ERROR|^READ|freed by|in main" | sed "s# /.*/# #"
```

```output
READ of size 31 at 0x503000000040 thread T0
    #3 0x5d4ddb4fc782 in main dangle.cpp:12
freed by thread T0 here:
    #7 0x5d4ddb4fc6eb in main dangle.cpp:11
```

(trimmed: the first line, with "heap-use-after-free", and the last line are left out)

- g++ 13.3 prints no warning here, even with `-Wall -Wextra`
- line 12 reads the text, but line 11 already freed it
- addresses are different on every run

---

## Somebody owns it again

```cpp dangle_fixed.cpp
// cpp24: the same program, but now somebody owns the text.
#include <iostream>
#include <string>
#include <string_view>

std::string make_greeting(const std::string& name) {
    return "a very warm welcome to you, " + name;
}

int main() {
    std::string s = make_greeting("Ada");       // s owns the text
    std::string_view v = s;                     // and v looks at it
    std::cout << v << '\n';
}
```

```sh
g++ -std=c++20 -g -fsanitize=address dangle_fixed.cpp -o dangle_fixed
./dangle_fixed
```

```output
a very warm welcome to you, Ada
```

- `s` lives until the end of `main`, so `v` is fine
- or skip the view and just keep the string

---

## The owner moved

```cpp grow.cpp
// cpp24: the owner is alive, but it moved house.
#include <iostream>
#include <span>
#include <vector>

int main() {
    std::vector<int> vec = {1, 2, 3};
    std::span<int> window = vec;
    vec.push_back(4);                   // no room left, so the vector moves
    std::cout << window[0] << '\n';     // the window still shows the old place
}
```

```sh
g++ -std=c++20 -g -Wall -Wextra -fsanitize=address grow.cpp -o grow
./grow 2>&1 | grep -E "ERROR|^READ|freed by|in main" | sed "s# /.*/# #"
```

```output
READ of size 4 at 0x502000000010 thread T0
    #0 0x5b8c480136e2 in main grow.cpp:10
freed by thread T0 here:
    #8 0x5b8c48013680 in main grow.cpp:9
```

(trimmed: only the two places that matter)

- `push_back` had no room, so the vector moved its numbers and freed the old place
- try `vec.reserve(10);` before the span is made: now there's room, and nothing moves
- to fix it, make the span again after the vector grew

---

## Clang sees one of them

```sh
clang++ -std=c++20 -fsyntax-only dangle.cpp
clang++ -std=c++20 -Wall -Wextra -fsyntax-only grow.cpp
```

```output
dangle.cpp:11:26: warning: object backing the pointer will be destroyed at the end of the full-expression [-Wdangling-gsl]
   11 |     std::string_view v = make_greeting("Ada");  // the string dies on this line
      |                          ^~~~~~~~~~~~~~~~~~~~
1 warning generated.
```

- the first file gets a warning, without any extra flags
- the second file prints nothing at all, although it's just as broken
- so use the warnings **and** the sanitizer

---

## Cheat sheet

- a view is a place and a length, and it owns nothing
- `void f(std::string_view text)` for text you only read
- `void f(std::span<const T> items)` for a row of things you only read
- `std::span<T>` if you want to write
- `.substr()`, `.first(n)`, `.subspan(i, n)` make a smaller window, without a copy
- never make a view of a temporary string
- don't let a vector grow while a span looks at it
- returning or storing a view? Ask who owns the data, or make a copy
- test with `-fsanitize=address`

Next: **cpp25_lambdas**, what the compiler makes out of a lambda
