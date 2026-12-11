<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ and clang++ (any versions with C++20; these outputs are from **g++ 13.3** and **clang 18** on Ubuntu 24.04, x86-64), plus `nm`/`objdump` (binutils) and `python3` for one cross-check.

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Each program is a single self-contained `.cpp` file. Several of them fail to compile on purpose.

---

## A CRC-32 table built by the compiler

```cpp crc.cpp
// cpp18 demo: a CRC-32 lookup table generated at compile time.
// CRC-32 as used by zlib, gzip, PNG and Ethernet (reflected polynomial 0xEDB88320).
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string_view>

constexpr std::array<std::uint32_t, 256> make_table() {
    std::array<std::uint32_t, 256> t{};
    for (std::uint32_t i = 0; i < 256; ++i) {
        std::uint32_t c = i;
        for (int k = 0; k < 8; ++k)
            c = (c & 1) ? 0xEDB88320u ^ (c >> 1) : c >> 1;
        t[i] = c;
    }
    return t;
}

constexpr auto table = make_table();          // computed by the compiler

constexpr std::uint32_t crc32(std::string_view s) {
    std::uint32_t c = 0xFFFFFFFFu;
    for (unsigned char ch : s)
        c = table[(c ^ ch) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

static_assert(table[1] == 0x77073096);        // the well-known first entries
static_assert(crc32("123456789") == 0xCBF43926);   // the standard check value

int main(int argc, char** argv) {
    constexpr std::uint32_t check = crc32("123456789");   // compile time
    std::printf("check   %08x\n", check);
    for (int i = 1; i < argc; ++i)                        // run time, same function
        std::printf("%-7s %08x\n", argv[i], crc32(argv[i]));
}
```

`constexpr auto table = make_table();` forces the compiler to run the loop. The two `static_assert`s test the table and the function on every build.

---

## Run it, and cross-check with zlib

```sh
g++ -std=c++20 -O2 -Wall crc.cpp -o crc && ./crc 123456789 hello
python3 -c 'import zlib; print("%08x" % zlib.crc32(b"hello"))'
```

```output
check   cbf43926
123456789 cbf43926
hello   3610a686
3610a686
```

- `check` was computed by the compiler; the arguments go through the **same** `crc32` at run time
- Python's `zlib.crc32` agrees: `3610a686`

---

## The same table, filled at run time

```cpp crc_rt.cpp
// cpp18 demo: the same table, filled at run time (for comparison with crc.cpp).
#include <cstdint>
#include <cstdio>
#include <cstring>

std::uint32_t table[256];                     // zero-initialized, lives in .bss

void make_table() {                           // must run before the first crc32()
    for (std::uint32_t i = 0; i < 256; ++i) {
        std::uint32_t c = i;
        for (int k = 0; k < 8; ++k)
            c = (c & 1) ? 0xEDB88320u ^ (c >> 1) : c >> 1;
        table[i] = c;
    }
}

std::uint32_t crc32(const char* s) {
    std::uint32_t c = 0xFFFFFFFFu;
    for (; *s; ++s)
        c = table[(c ^ (unsigned char)*s) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

int main(int argc, char** argv) {
    make_table();
    std::printf("check   %08x\n", crc32("123456789"));
    for (int i = 1; i < argc; ++i)
        std::printf("%-7s %08x\n", argv[i], crc32(argv[i]));
}
```

```sh
g++ -std=c++20 -O2 -Wall crc_rt.cpp -o crc_rt && ./crc_rt hello
```

```output
check   cbf43926
hello   3610a686
```

Same results; the difference is where the table lives (next slide).

---

## Where the table went

```sh
nm -C -S crc | grep ' table'
nm -C -S crc_rt | grep ' table'
```

```output
0000000000002020 0000000000000400 r table
0000000000004040 0000000000000400 B table
```

```sh
objdump -s -j .rodata --start-address=0x2020 --stop-address=0x2040 crc | tail -2
objdump -d --no-show-raw-insn crc | grep cbf43926
```

```output
 2020 00000000 96300777 2c610eee ba510999  .....0.w,a...Q..
 2030 19c46d07 8ff46a70 35a563e9 a395649e  ..m...jp5.c...d.
    1088:	mov    $0xcbf43926,%edx
```

- constexpr build: `table` is `0x400` bytes (1 KiB) of **read-only data** (`r`, lowercase: internal linkage)
- run-time build: `B`, zero-filled `.bss`, filled by `make_table()` at startup
- the bytes `96300777` are `0x77073096` little-endian, the entry the `static_assert` checked
- the check value is just an immediate in a `mov`. Your addresses may differ; use the one `nm` printed

---

## Not an optimizer trick

```sh
g++ -std=c++20 -O0 crc.cpp -o crc0 && nm -C -S crc0 | grep ' table'
```

```output
0000000000002020 0000000000000400 r table
```

Even at `-O0` the table is read-only data: a constexpr variable **must** be computed at compile time.

---

## constexpr means "may", not "must"

```cpp when.cpp
// cpp18 demo: constexpr means "may be evaluated at compile time", not "is".
#include <cstdio>

constexpr int fib(int n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); }

int main() {
    int a = fib(25);                 // allowed at run time: a plain call at -O0
    constexpr int b = fib(25);       // required at compile time: a constant
    std::printf("%d %d\n", a, b);
}
```

```sh
g++ -std=c++20 -O0 when.cpp -o when && ./when
objdump -d --no-show-raw-insn -C when | grep -A12 '<main>:' | grep -E 'call|0x12511'
clang++ -std=c++20 -O0 when.cpp -o when && ./when
objdump -d --no-show-raw-insn -C when | grep -A12 '<main>:' | grep -E 'call|0x12511|0x19'
```

```output
75025 75025
    1155:	movl   $0x12511,-0x8(%rbp)
    115c:	movl   $0x12511,-0x4(%rbp)
    1166:	mov    $0x12511,%edx
75025 75025
    1148:	mov    $0x19,%edi
    114d:	call   1180 <fib(int)>
    1155:	movl   $0x12511,-0x8(%rbp)
    1166:	mov    $0x12511,%edx
    116d:	call   1030 <printf@plt>
```

- `0x12511` is 75025. g++ at `-O0` folded **both** calls into constants (no `call fib`)
- clang at `-O0` loads 25 (`0x19`) and **calls** `fib` at run time for `a`; only `b` is a constant
- both are correct: only a constant context (`constexpr` variable, template argument, `static_assert`) forces compile time

---

## consteval: compile time only

```cpp immediate.cpp
// cpp18 demo: consteval functions must run at compile time.
constexpr int sq_cx(int x) { return x * x; }
consteval int sq_ce(int x) { return x * x; }

int main(int argc, char**) {
    int a = sq_cx(argc);             // fine: constexpr can run at run time
    int b = sq_ce(7);                // fine: 49 is computed by the compiler
    int c = sq_ce(argc);             // error: argc is not a constant
    return a + b + c;
}
```

```sh
g++ -std=c++20 -c immediate.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -4
```

```output
immediate.cpp:8:18: error: ‘argc’ is not a constant expression
    8 |     int c = sq_ce(argc);             // error: argc is not a constant
```

`sq_cx(argc)` and `sq_ce(7)` are fine; a `consteval` call with a run-time value is an error.

---

## Undefined behaviour is a compile error here

```cpp ub.cpp
// cpp18 demo: undefined behaviour is an error during constant evaluation.
#include <climits>

constexpr int next(int x) { return x + 1; }
constexpr int third(const int* p) { return p[3]; }

int main() {
    constexpr int a = next(INT_MAX);         // signed overflow
    constexpr int arr[3] = {1, 2, 3};
    constexpr int b = third(arr);            // reads past the end
    return a + b;
}
```

```sh
g++ -std=c++20 -c ub.cpp -o /dev/null 2>&1 | grep -E 'error|in .constexpr. expansion' | head -6
clang++ -std=c++20 -c ub.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -6
```

```output
ub.cpp:8:27:   in ‘constexpr’ expansion of ‘next(2147483647)’
ub.cpp:8:35: error: overflow in constant expression [-fpermissive]
ub.cpp:10:28:   in ‘constexpr’ expansion of ‘third(((const int*)(& arr)))’
ub.cpp:5:47: error: array subscript value ‘3’ is outside the bounds of array ‘arr’ of type ‘const int [3]’
ub.cpp:8:19: error: constexpr variable 'a' must be initialized by a constant expression
ub.cpp:4:38: note: value 2147483648 is outside the range of representable values of type 'int'
ub.cpp:8:23: note: in call to 'next(2147483647)'
ub.cpp:10:19: error: constexpr variable 'b' must be initialized by a constant expression
ub.cpp:5:44: note: read of dereferenced one-past-the-end pointer is not allowed in a constant expression
ub.cpp:10:23: note: in call to 'third(&arr[0])'
```

- signed overflow in `next(INT_MAX)` and the read past the end in `third` are rejected by both compilers
- an expression with UB is not a constant expression, so `static_assert` tests double as a free sanitizer, for the inputs you test

---

## constinit: constant init, not const

```cpp init.cpp
// cpp18 demo: constinit requires constant initialization, but is not const.
int slow() { return 42; }                    // not constexpr
constexpr int fast() { return 42; }

constinit int counter = fast();              // OK: initialized at compile time
constinit int bad = slow();                  // error: needs a run-time call

int main() {
    ++counter;                               // OK: constinit does not mean const
    return counter;
}
```

```sh
g++ -std=c++20 -c init.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -4
clang++ -std=c++20 -c init.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -4
```

```output
init.cpp:6:15: error: ‘constinit’ variable ‘bad’ does not have a constant initializer
    6 | constinit int bad = slow();                  // error: needs a run-time call
init.cpp:6:25: error: call to non-‘constexpr’ function ‘int slow()’
    6 | constinit int bad = slow();                  // error: needs a run-time call
init.cpp:6:15: error: variable does not have a constant initializer
    6 | constinit int bad = slow();                  // error: needs a run-time call
init.cpp:6:1: note: required by 'constinit' specifier here
    6 | constinit int bad = slow();                  // error: needs a run-time call
```

- `bad` needs a call to the non-constexpr `slow()`, so both compilers reject it
- `counter` is fine, and `++counter` in `main` shows it is **not** const

---

## if constexpr discards the other branch

```cpp ifc.cpp
// cpp18 demo: if constexpr discards the branch that does not apply.
#include <cstdio>
#include <string>
#include <type_traits>

template <typename T>
std::size_t length(const T& x) {
#ifdef PLAIN
    if (std::is_integral_v<T>)               // a normal if: both branches compiled
#else
    if constexpr (std::is_integral_v<T>)     // the false branch is discarded
#endif
        return std::to_string(x).size();
    else
        return x.size();
}

int main() {
    std::printf("%zu %zu\n", length(12345), length(std::string("hello")));
}
```

```sh
g++ -std=c++20 -DPLAIN -c ifc.cpp -o /dev/null 2>&1 | grep -E 'error' | head -3
g++ -std=c++20 -O2 -Wall ifc.cpp -o ifc && ./ifc
```

```output
ifc.cpp:15:18: error: request for member ‘size’ in ‘x’, which is of non-class type ‘const int’
ifc.cpp:13:30: error: no matching function for call to ‘to_string(const std::__cxx11::basic_string<char>&)’
5 5
```

- with a plain `if` (`-DPLAIN`) both branches must compile for every `T`: `int` has no `.size()`, and there is no `to_string(std::string)`
- with `if constexpr` it prints `5 5`: five digits, five letters

---

## The compiler has limits

```cpp limit.cpp
// cpp18 demo: the compiler limits how much work constant evaluation may do.
constexpr long sum(long n) {
    long s = 0;
    for (long i = 0; i < n; ++i) s += i;
    return s;
}

constexpr long ok = sum(100000);
constexpr long too_much = sum(1000000);

int main() { return ok + too_much > 0; }
```

```sh
g++ -std=c++20 -c limit.cpp -o /dev/null 2>&1 | grep -E 'error' | head -3
g++ -std=c++20 -fconstexpr-loop-limit=2000000 -c limit.cpp -o /dev/null 2>&1 | grep -E 'error' | head -3
echo "(no error with -fconstexpr-loop-limit=2000000)"
```

```output
limit.cpp:4:5: error: ‘constexpr’ loop iteration count exceeds limit of 262144 (use ‘-fconstexpr-loop-limit=’ to increase the limit)
(no error with -fconstexpr-loop-limit=2000000)
```

100 000 iterations are fine, a million exceed g++'s default of 262144; the flag the message names raises it.

---

## std::vector at compile time

```cpp vec.cpp
// cpp18 demo: C++20 allows new/delete (and std::vector) during constant evaluation,
// but the memory must be freed before the evaluation ends.
#include <vector>

constexpr int sum_squares(int n) {
    std::vector<int> v;                      // allocates at compile time
    for (int i = 1; i <= n; ++i) v.push_back(i * i);
    int s = 0;
    for (int x : v) s += x;
    return s;                                // v is freed here
}
static_assert(sum_squares(10) == 385);

#ifdef KEEP
constexpr std::vector<int> kept{1, 2, 3};    // the allocation would outlive it
#endif

int main() { return sum_squares(3); }
```

```sh
g++ -std=c++20 -O2 -Wall vec.cpp -o vec && ./vec; echo "exit code $?"
g++ -std=c++20 -DKEEP -c vec.cpp -o /dev/null 2>&1 | grep -E 'error' | head -2
```

```output
exit code 14
/usr/include/c++/13/bits/allocator.h:195:52: error: ‘std::vector<int>(std::initializer_list<int>{((const int*)(& const int [3]{1, 2, 3})), 3}, std::allocator<int>())’ is not a constant expression because it refers to a result of ‘operator new’
```

- the vector allocates and frees inside the compiler; `static_assert(sum_squares(10) == 385)` passed
- exit code 14 = 1 + 4 + 9
- a `constexpr std::vector` **variable** (`-DKEEP`) is rejected: compile-time memory must be freed before the evaluation ends

---

## is_constant_evaluated

```cpp eval.cpp
// cpp18 demo: one function, two implementations: one for the compiler, one for run time.
#include <cstdio>
#include <type_traits>

constexpr int popcount(unsigned x) {
    if (std::is_constant_evaluated()) {      // during constant evaluation
        int n = 0;
        for (; x; x &= x - 1) ++n;           // plain loop: always allowed
        return n;
    } else {
        return __builtin_popcount(x);        // run time: may become one instruction
    }
}

constexpr int wrong(unsigned x) {
    if constexpr (std::is_constant_evaluated())  // a mistake: always true here
        return 1;
    else
        return 0;
}

int main(int argc, char**) {
    constexpr int a = popcount(0xFF);
    int b = popcount(argc + 254);            // 255 when run with no arguments
    std::printf("%d %d %d\n", a, b, wrong(argc));
}
```

```sh
g++ -std=c++20 -O2 -Wall eval.cpp -o eval 2>&1 | grep -E 'warning'
./eval
g++ -std=c++20 -O2 -march=x86-64-v2 eval.cpp -S -o - | grep popcnt
```

```output
eval.cpp:16:45: warning: ‘std::is_constant_evaluated’ always evaluates to true in ‘if constexpr’ [-Wtautological-compare]
8 8 1
	popcntl	%ecx, %ecx
```

- `8 8`: the loop (compile time) and the builtin (run time) agree; `wrong()` returns `1` even at run time
- g++ warns: inside `if constexpr` the test is itself constant, so always true (C++23 has `if consteval`)
- with `-march=x86-64-v2` the run-time path is one `popcnt` instruction

---

## Cheat sheet

- a **constexpr variable** must be computed at compile time, and is const
- a **constexpr function** may run at compile time or at run time; only a constant context forces compile time
- **consteval**: every call must be a constant; a run-time argument is an error
- **constinit**: static/thread storage initialized at compile time, but not const
- **if constexpr** discards the false branch inside templates
- UB during constant evaluation is a compile error: put `static_assert` tests next to constexpr code
- C++20 allows `new`/`std::vector` in constant evaluation, if freed before it ends
- compilers limit constant evaluation (`-fconstexpr-loop-limit`); keep it to tables and checks

Next: **cpp19**, concepts.
