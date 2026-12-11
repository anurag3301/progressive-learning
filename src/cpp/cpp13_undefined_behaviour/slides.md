<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell on x86-64 with g++ and clang++. These outputs are from **g++ 13.3** and **clang 18.1** on Ubuntu 24.04, plus `objdump` from binutils.

```sh
g++ --version | head -1
clang++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
Ubuntu clang version 18.1.3 (1ubuntu1)
```

Undefined behaviour has no required result, so **other compilers, versions or flags may print something different**. That is the point of every slide below.

---

## Signed overflow in a loop

```cpp loop.cpp
// Signed overflow in a loop: i * 1000000000 overflows int when i == 3.
#include <iostream>

int main() {
    for (int i = 0; i < 4; ++i)
        std::cout << i * 1000000000 << '\n';
}
```

```sh
g++ -O0 loop.cpp -o loop && ./loop
```

```output
0
1000000000
2000000000
-1294967296
```

At `-O0`: four lines, the last one wrapped to a negative number. `3 * 1000000000` does not fit in an `int`: that multiplication is undefined.

---

## At -O2 the loop never ends

```sh
g++ -O2 loop.cpp -o loop && timeout 1 ./loop | head -8
timeout 2 ./loop > /dev/null; echo "exit status $?"
```

```output
loop.cpp: In function ‘int main()’:
loop.cpp:6:40: warning: iteration 3 invokes undefined behavior [-Waggressive-loop-optimizations]
    6 |         std::cout << i * 1000000000 << '\n';
      |                                        ^~~~
loop.cpp:5:23: note: within this loop
    5 |     for (int i = 0; i < 4; ++i)
      |                     ~~^~~
0
1000000000
2000000000
-1294967296
-294967296
705032704
1705032704
-1589934592
exit status 124
```

- g++ warns: **iteration 3 invokes undefined behavior**
- then it keeps printing past four lines; `head` cuts it off after eight
- exit status **124**: `timeout` had to kill it

---

## Why: the loop test was removed

```sh
g++ -O2 -S -o - loop.cpp 2>/dev/null | grep -A40 '^main:' | grep -v -e cfi -e '^\.LFB' -e endbr
```

```output
main:
	pushq	%r12
	pushq	%rbp
	leaq	_ZSt4cout(%rip), %rbp
	pushq	%rbx
	xorl	%ebx, %ebx
	subq	$16, %rsp
	movq	%fs:40, %rax
	movq	%rax, 8(%rsp)
	xorl	%eax, %eax
	leaq	7(%rsp), %r12
.L4:
	movq	%rbp, %rdi
	movl	%ebx, %esi
	call	_ZNSolsEi@PLT
	movb	$10, 7(%rsp)
	movq	%rax, %rdi
	movq	(%rax), %rax
	movq	-24(%rax), %rax
	cmpq	$0, 16(%rdi,%rax)
	je	.L2
	movl	$1, %edx
	movq	%r12, %rsi
	call	_ZSt16__ostream_insertIcSt11char_traitsIcEERSt13basic_ostreamIT_T0_ES6_PKS3_l@PLT
.L3:
	addl	$1000000000, %ebx
	jmp	.L4
	.p2align 4,,10
	.p2align 3
.L2:
	movl	$10, %esi
```

- `i` is gone: `%ebx` holds the product and grows by `$1000000000` each pass (`.L3`)
- `i < 4` would become "product < 4000000000", always true for an `int` that never overflows
- so the loop ends in `jmp .L4`: no compare at all

---

## Other compilers, other results

```sh
clang++ -O2 loop.cpp -o loop && ./loop
g++ -O2 -fwrapv loop.cpp -o loop && ./loop
```

```output
0
1000000000
2000000000
-1294967296
```

```output
0
1000000000
2000000000
-1294967296
```

- clang 18 at `-O2` stops after four lines; neither compiler is wrong
- `-fwrapv` defines signed overflow as wrap-around: a g++ dialect, not standard C++

---

## An overflow check that gets deleted

```cpp check.cpp
// An "overflow check" that relies on wrap-around.
#include <climits>
#include <cstdio>

__attribute__((noinline)) bool will_overflow(int x) {
    return x + 1 < x;          // UB when x == INT_MAX
}

int main() {
    std::printf("will_overflow(INT_MAX) = %d\n", will_overflow(INT_MAX));
}
```

```sh
g++ -O0 check.cpp -o check && ./check
g++ -O2 check.cpp -o check && ./check
objdump -d --no-show-raw-insn -C check | grep -A3 '<will_overflow(int)>:'
```

```output
will_overflow(INT_MAX) = 0
will_overflow(INT_MAX) = 0
0000000000001180 <will_overflow(int)>:
    1180:	endbr64
    1184:	xor    %eax,%eax
    1186:	ret
```

- `x + 1` never wraps in a valid program, so `x + 1 < x` is always false
- the whole function is `xor %eax,%eax; ret`: return 0, at both `-O0` and `-O2`

---

## Dereference first, check later

```cpp nullcheck.cpp
// Dereference first, check later: the check is dead code to the optimizer.
#include <cstdio>

__attribute__((noinline)) int read_or_default(int* p) {
    int v = *p;                // if p is null, this is UB ...
    if (p == nullptr)          // ... so p cannot be null here
        return -1;
    return v;
}

int main() {
    int x = 42;
    std::printf("%d\n", read_or_default(&x));
}
```

```sh
g++ -O2 -c nullcheck.cpp -o nullcheck.o
objdump -d --no-show-raw-insn -C nullcheck.o | grep -A3 '<read_or_default(int\*)>:'
g++ -O2 -fno-delete-null-pointer-checks -c nullcheck.cpp -o nullcheck.o
objdump -d --no-show-raw-insn -C nullcheck.o | grep -A8 '<read_or_default(int\*)>:'
```

```output
0000000000000000 <read_or_default(int*)>:
   0:	endbr64
   4:	mov    (%rdi),%eax
   6:	ret
```

```output
0000000000000000 <read_or_default(int*)>:
   0:	endbr64
   4:	test   %rdi,%rdi
   7:	mov    $0xffffffff,%eax
   c:	cmovne (%rdi),%eax
   f:	ret
```

(trimmed: the blank lines and next section header that `grep -A8` also caught.)

- `*p` was read, so `p` cannot be null afterwards: the `return -1` is dead code; one load and `ret`
- with `-fno-delete-null-pointer-checks` the `test %rdi,%rdi` is back (the Linux kernel builds with this flag)

---

## One past the end

```cpp bounds.cpp
// Off-by-one read past the end of an array.
#include <cstdio>

int table[4] = {1, 2, 3, 4};

__attribute__((noinline)) bool exists(int v) {
    for (int i = 0; i <= 4; ++i)   // i == 4 reads table[4]: out of bounds
        if (table[i] == v)
            return true;
    return false;
}

int main() {
    std::printf("exists(42) = %d\n", exists(42));
}
```

```sh
g++ -O0 bounds.cpp -o bounds && ./bounds
g++ -O2 bounds.cpp -o bounds && ./bounds
objdump -d --no-show-raw-insn -C bounds | grep -A3 '<exists(int)>:'
clang++ -O2 bounds.cpp -o bounds && ./bounds
```

```output
exists(42) = 0
exists(42) = 1
0000000000001180 <exists(int)>:
    1180:	endbr64
    1184:	mov    $0x1,%eax
    1189:	ret
exists(42) = 0
```

- g++ `-O2`: 42 "exists". Reaching `table[4]` is impossible in a valid program, so one of the first four must have matched
- the function became `mov $0x1,%eax; ret`
- clang 18 returns 0 here: both answers are allowed

---

## Falling off the end of a function

```cpp noreturn.cpp
// Flowing off the end of a non-void function is UB.
#include <cstdio>

__attribute__((noinline)) int sign(int x) {
    if (x > 0) return 1;
    if (x < 0) return -1;
    // forgot: return 0;
}

int main() {
    std::setvbuf(stdout, nullptr, _IONBF, 0);   // unbuffered: output survives a crash
    std::printf("sign(5) = %d\n", sign(5));
    std::printf("sign(0) = %d\n", sign(0));
}
```

```sh
g++ -O0 noreturn.cpp -o noreturn; ./noreturn
g++ -O2 noreturn.cpp -o noreturn 2>/dev/null; ./noreturn
objdump -d --no-show-raw-insn -C noreturn | grep -A6 '<sign(int)>:'
```

```output
noreturn.cpp: In function ‘int sign(int)’:
noreturn.cpp:8:1: warning: control reaches end of non-void function [-Wreturn-type]
    8 | }
      | ^
+ ./noreturn
sign(5) = 1
Illegal instruction (core dumped)
sign(5) = 1
sign(0) = -1
+ objdump -d --no-show-raw-insn -C noreturn
+ grep -A6 <sign(int)>:
00000000000011d0 <sign(int)>:
    11d0:	endbr64
    11d4:	xor    %eax,%eax
    11d6:	test   %edi,%edi
    11d8:	setg   %al
    11db:	lea    -0x1(%rax,%rax,1),%eax
    11df:	ret
```

- g++ warns even without `-Wall` (`-Wreturn-type`)
- `-O0`: a trap at the end of `sign`, so `sign(0)` dies with **Illegal instruction**
- `-O2`: `sign(0) = -1`. The compiler assumed 0 never arrives and computes `2 * (x > 0) - 1`, no branch

---

## Lifetime: a pointer into a vector that grew

```cpp lifetime.cpp
// Using an object after its lifetime ended: a pointer into a vector that grew.
#include <cstdio>
#include <vector>

int main() {
    std::vector<int> v = {1, 2, 3};
    int* first = &v[0];
    v.push_back(4);                    // may reallocate: first now dangles
    std::printf("*first = %d\n", *first);
}
```

```sh
g++ -O2 lifetime.cpp -o lifetime && ./lifetime
g++ -O1 -g -fsanitize=address lifetime.cpp -o lifetime && ./lifetime 2>&1 | grep -E 'ERROR|READ|lifetime.cpp|freed by|realloc_insert|SUMMARY'
```

```output
*first = -859299633
==2113==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010 at pc 0x5b5b2958f946 bp 0x7ffcbcd2ff50 sp 0x7ffcbcd2ff40
READ of size 4 at 0x502000000010 thread T0
    #0 0x5b5b2958f945 in main /tmp/sl_cpp13_undefined_behaviour/lifetime.cpp:9
freed by thread T0 here:
    #4 0x5b5b2958ff0f in void std::vector<int, std::allocator<int> >::_M_realloc_insert<int>(__gnu_cxx::__normal_iterator<int*, std::vector<int, std::allocator<int> > >, int&&) /usr/include/c++/13/bits/vector.tcc:519
    #6 0x5b5b2958f54e in main /tmp/sl_cpp13_undefined_behaviour/lifetime.cpp:6
SUMMARY: AddressSanitizer: heap-use-after-free /tmp/sl_cpp13_undefined_behaviour/lifetime.cpp:9 in main
```

- plain `-O2`: a garbage number, no crash, no warning
- AddressSanitizer: **heap-use-after-free** at line 9, freed inside `_M_realloc_insert` called from the `push_back` on line 6
- (your paths and addresses will differ)

---

## constexpr must reject UB

```cpp constexpr_ub.cpp
// Constant evaluation is not allowed to contain UB: the compiler must reject it.
#include <climits>

constexpr int next(int x) { return x + 1; }

static_assert(next(41) == 42);        // fine
static_assert(next(INT_MAX) > 0);     // overflow: compile error, not a silent wrap

int main() {}
```

```sh
g++ -std=c++20 -c constexpr_ub.cpp -o /dev/null
```

```output
constexpr_ub.cpp:7:29: error: non-constant condition for static assertion
    7 | static_assert(next(INT_MAX) > 0);     // overflow: compile error, not a silent wrap
      |               ~~~~~~~~~~~~~~^~~
constexpr_ub.cpp:7:19:   in ‘constexpr’ expansion of ‘next(2147483647)’
constexpr_ub.cpp:7:29: error: overflow in constant expression [-fpermissive]
```

A constant expression may not contain undefined behaviour, so the compiler **must** catch it: `overflow in constant expression`. `static_assert` tests are a cheap UB check for the inputs you test.

---

## UBSan finds all four

```sh
g++ -O2 -fsanitize=undefined loop.cpp -o loop && ./loop
g++ -O2 -fsanitize=undefined check.cpp -o check && ./check
g++ -O2 -fsanitize=undefined bounds.cpp -o bounds && ./bounds 2>&1 | head -2
g++ -O2 -fsanitize=undefined noreturn.cpp -o noreturn 2>/dev/null; ./noreturn
```

```output
loop.cpp:6:40: runtime error: signed integer overflow: 3 * 1000000000 cannot be represented in type 'int'
0
1000000000
2000000000
-1294967296
check.cpp:6:14: runtime error: signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'
will_overflow(INT_MAX) = 1
bounds.cpp:8:20: runtime error: index 4 out of bounds for type 'int [4]'
bounds.cpp:8:20: runtime error: load of address 0x5cc57804a050 with insufficient space for an object of type 'int'
sign(5) = 1
noreturn.cpp:4:31: runtime error: execution reached the end of a value-returning function without returning a value
```

- each report gives file, line and what went wrong; the loop now stops after four lines
- `will_overflow` now returns 1: the checks changed what the optimizer could assume
- (output went to a file here, so the `runtime error` line came out before the loop's buffered numbers)

---

## Make UBSan fatal in tests

```sh
g++ -O2 -fsanitize=undefined -fno-sanitize-recover=all check.cpp -o check; ./check; echo "exit status $?"
```

```output
check.cpp:6:14: runtime error: signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'
exit status 1
```

- by default UBSan reports and keeps running; `-fno-sanitize-recover=all` stops at the first error with **exit status 1**, which is what CI needs
- it only checks paths your tests execute; combine it with `-fsanitize=address` in the same build

---

## The fixes

```cpp fixed.cpp
// Three ways to write the overflow check without UB.
#include <climits>
#include <cstdio>

bool will_overflow_cmp(int x) { return x == INT_MAX; }      // compare first

bool will_overflow_builtin(int x) {                           // GCC/Clang builtin
    int r;
    return __builtin_add_overflow(x, 1, &r);
}

bool will_overflow_unsigned(int x) {                          // unsigned wraps, by definition
    return static_cast<unsigned>(x) + 1u > static_cast<unsigned>(INT_MAX);
}

int main() {
    std::printf("cmp=%d builtin=%d unsigned=%d\n", will_overflow_cmp(INT_MAX),
                will_overflow_builtin(INT_MAX), will_overflow_unsigned(INT_MAX));
    unsigned u = UINT_MAX;
    std::printf("UINT_MAX + 1 = %u\n", u + 1);
}
```

```sh
g++ -O2 -Wall fixed.cpp -o fixed && ./fixed
```

```output
cmp=1 builtin=1 unsigned=1
UINT_MAX + 1 = 0
```

- check **before** the operation: compare with `INT_MAX`, use `__builtin_add_overflow`, or work in `unsigned`
- unsigned arithmetic wraps by definition: `UINT_MAX + 1` is 0, no UB

---

## Cheat sheet

- **undefined behaviour**: the standard imposes no requirements, for the whole execution, not just the bad line
- the optimizer **assumes** UB never happens and uses that as a fact
- common UB: signed overflow, out-of-bounds access, null dereference, use after free, uninitialized reads, missing `return`, data races
- unsigned overflow is **not** UB: it wraps
- an overflow check must come **before** the operation (`x == INT_MAX`, `__builtin_add_overflow`)
- different compilers, versions and flags give different results: "it works" proves nothing
- compile with `-Wall -Wextra`; test with `-fsanitize=undefined,address -fno-sanitize-recover=all`
- constant evaluation must reject UB: `static_assert` makes cheap tests

Next: **cpp14**, new, delete and allocators.
