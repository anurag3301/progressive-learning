<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` and `g++` (with AddressSanitizer, which ships with g++). These outputs are from **rustc 1.75** and **g++ 13.3** on Ubuntu 24.04. Every program is one file, built with `rustc` directly, no Cargo.

```sh
g++ --version | head -1
rustc --version
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

Several commands fail to compile **on purpose**: they switch on a `#[cfg(...)]` block with `--cfg`.

---

## Iterator invalidation in C++

```cpp invalidate.cpp
// rust02: the classic iterator-invalidation bug, in C++.
// Range-for keeps an iterator into v; push_back may reallocate the buffer,
// and the iterator then points into freed memory. Compiles without a warning.
#include <cstdio>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3, 4};
    std::printf("size %zu, capacity %zu, data %p\n", v.size(), v.capacity(), (void*)v.data());
    for (int x : v) {
        if (x % 2 == 0)
            v.push_back(x * 10);  // may reallocate: every iterator into v dangles
    }
    std::printf("size %zu, capacity %zu, data %p\n", v.size(), v.capacity(), (void*)v.data());
}
```

```sh
g++ -std=c++20 -O1 -g -Wall -Wextra invalidate.cpp -o inval_cpp && ./inval_cpp
```

```output
size 4, capacity 4, data 0x577560f382b0
size 6, capacity 8, data 0x577560f392e0
```

- no warning, and the run "works": capacity 4 grows to 8 and the data pointer changes
- the loop kept reading the **old** buffer after `push_back` freed it; that is undefined behaviour, so the final size can differ between runs (this one happened to print 6)

---

## AddressSanitizer sees the use after free

```sh
g++ -std=c++20 -O1 -g -fsanitize=address invalidate.cpp -o inval_asan && ./inval_asan 2>&1 | head -24
```

```output
=================================================================
==4349==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000018 at pc 0x5ee4093a6a2e bp 0x7ffc7f3056b0 sp 0x7ffc7f3056a0
READ of size 4 at 0x502000000018 thread T0
    #0 0x5ee4093a6a2d in main /tmp/sl_rust02_borrowing/invalidate.cpp:10
    #1 0x7f677a62a1c9 in __libc_start_call_main ../sysdeps/nptl/libc_start_call_main.h:58
    #2 0x7f677a62a28a in __libc_start_main_impl ../csu/libc-start.c:360
    #3 0x5ee4093a6304 in _start (/tmp/sl_rust02_borrowing/inval_asan+0x1304) (BuildId: 385af9f0d9d37c5a47d71292f4697cf54735ec68)

0x502000000018 is located 8 bytes inside of 16-byte region [0x502000000010,0x502000000020)
freed by thread T0 here:
    #0 0x7f677aeff5e8 in operator delete(void*, unsigned long) ../../../../src/libsanitizer/asan/asan_new_delete.cpp:164
    #1 0x5ee4093a7315 in std::__new_allocator<int>::deallocate(int*, unsigned long) /usr/include/c++/13/bits/new_allocator.h:172
    #2 0x5ee4093a7315 in std::allocator<int>::deallocate(int*, unsigned long) /usr/include/c++/13/bits/allocator.h:210
    #3 0x5ee4093a7315 in std::allocator_traits<std::allocator<int> >::deallocate(std::allocator<int>&, int*, unsigned long) /usr/include/c++/13/bits/alloc_traits.h:517
    #4 0x5ee4093a7315 in std::_Vector_base<int, std::allocator<int> >::_M_deallocate(int*, unsigned long) /usr/include/c++/13/bits/stl_vector.h:390
    #5 0x5ee4093a7315 in void std::vector<int, std::allocator<int> >::_M_realloc_insert<int>(__gnu_cxx::__normal_iterator<int*, std::vector<int, std::allocator<int> > >, int&&) /usr/include/c++/13/bits/vector.tcc:519
```

(trimmed: the "previously allocated by" section is left out.)

- a 4-byte read at `invalidate.cpp:10`, the range-for itself
- **freed by** `_M_realloc_insert`, inside `push_back`
- 8 bytes into a 16-byte region: element 2 of the old four-int buffer

---

## The same loop in Rust: E0502

```rust invalidate.rs
// rust02: the same iterator-invalidation bug in Rust. rustc rejects it (E0502).
fn main() {
    let mut v = vec![1, 2, 3, 4];
    for x in &v {
        if x % 2 == 0 {
            v.push(x * 10); // mutable borrow while the loop's shared borrow is alive
        }
    }
    println!("{:?}", v);
}
```

```sh
rustc --edition 2021 invalidate.rs -o inval_rs
```

```output
error[E0502]: cannot borrow `v` as mutable because it is also borrowed as immutable
 --> invalidate.rs:6:13
  |
4 |     for x in &v {
  |              --
  |              |
  |              immutable borrow occurs here
  |              immutable borrow later used here
5 |         if x % 2 == 0 {
6 |             v.push(x * 10); // mutable borrow while the loop's shared borrow is alive
  |             ^^^^^^^^^^^^^^ mutable borrow occurs here

error: aborting due to previous error

For more information about this error, try `rustc --explain E0502`.
```

`for x in &v` holds a shared borrow for the whole loop; `v.push` needs a mutable one. Shared and mutable at once is not allowed, so the bug never compiles.

---

## Three loops that compile

```rust fixes.rs
// rust02: three ways to write the loop that rustc accepts.
fn main() {
    // 1. index loop: no borrow is held across the push; the bound is read once
    let mut a = vec![1, 2, 3, 4];
    let n = a.len();
    for i in 0..n {
        if a[i] % 2 == 0 {
            a.push(a[i] * 10);
        }
    }
    println!("index loop : {:?}", a);

    // 2. collect first (shared borrow ends), then extend (mutable borrow)
    let mut b = vec![1, 2, 3, 4];
    let extra: Vec<i32> = b.iter().filter(|x| *x % 2 == 0).map(|x| x * 10).collect();
    b.extend(extra);
    println!("collect    : {:?}", b);

    // 3. build a new vector instead of mutating the one being read
    let c = vec![1, 2, 3, 4];
    let d: Vec<i32> = c.iter().copied()
        .chain(c.iter().filter(|x| *x % 2 == 0).map(|x| x * 10))
        .collect();
    println!("new vector : {:?}", d);
}
```

```sh
rustc --edition 2021 fixes.rs -o fixes && ./fixes
```

```output
index loop : [1, 2, 3, 4, 20, 40]
collect    : [1, 2, 3, 4, 20, 40]
new vector : [1, 2, 3, 4, 20, 40]
```

- index loop: each `a[i]` is a short borrow; the bound `n` is read **once**, so the new elements are not visited
- collect, then extend; or build a new vector
- all give six elements, the answer the C++ loop should have given

---

## What no-aliasing buys the optimizer

```rust alias.rs
// rust02: what "no aliasing for &mut" buys the optimizer.
// Two &mut parameters can never point at the same i32, so rustc marks them
// noalias and LLVM may return the constant 1 without reloading *a.
#[no_mangle]
pub fn store_two(a: &mut i32, b: &mut i32) -> i32 {
    *a = 1;
    *b = 2;
    *a
}
```

```cpp alias.cpp
// rust02: the same function in C++. a and b may point at the same int,
// so the compiler must reload *a after the store through b.
int store_two(int& a, int& b) {
    a = 1;
    b = 2;
    return a;
}

// With the (non-standard) __restrict extension, the programmer promises no aliasing.
int store_two_restrict(int& __restrict a, int& __restrict b) {
    a = 1;
    b = 2;
    return a;
}
```

---

## The assembly

```sh
rustc -O --edition 2021 --crate-type=lib --emit asm -C llvm-args=-x86-asm-syntax=intel alias.rs -o alias_rs.s
grep -A4 '^store_two:' alias_rs.s
g++ -O2 -S -masm=intel -fno-asynchronous-unwind-tables alias.cpp -o alias_cpp.s
grep -A6 '^_Z9store_twoRiS_:' alias_cpp.s
grep -A6 '^_Z18store_two_restrictRiS_:' alias_cpp.s
```

```output
store_two:
	.cfi_startproc
	mov	dword ptr [rdi], 1
	mov	dword ptr [rsi], 2
	mov	eax, 1
_Z9store_twoRiS_:
.LFB0:
	.cfi_startproc
	endbr64
	mov	DWORD PTR [rdi], 1
	mov	DWORD PTR [rsi], 2
	mov	eax, DWORD PTR [rdi]
_Z18store_two_restrictRiS_:
.LFB1:
	.cfi_startproc
	endbr64
	mov	DWORD PTR [rdi], 1
	mov	eax, 1
	mov	DWORD PTR [rsi], 2
```

- Rust: store 1, store 2, return the **constant** 1; two `&mut` can never alias
- C++: after the two stores it **reloads** `a` (`mov eax, DWORD PTR [rdi]`), because `a` and `b` may be the same int
- with `__restrict`, g++ also returns the constant 1, but nobody checks that promise

---

## The rules one at a time

```rust borrows.rs
// rust02: the borrow rules, one case at a time.
// Build with --cfg mutmut or --cfg scope to see the errors.
fn main() {
    // two-phase borrow: v.push(v.len()) is accepted
    let mut v = vec![10, 20];
    v.push(v.len());
    println!("two-phase  : {:?}", v);

    // non-lexical lifetimes: r's borrow ends at its last use
    let mut s = String::from("hi");
    let r = &s;
    println!("shared     : {}", r);
    s.push('!'); // fine: r is not used after this point
    println!("after push : {}", s);

    // two mutable borrows at once: E0499
    #[cfg(mutmut)]
    {
        let m1 = &mut s;
        let m2 = &mut s;
        m1.push('?');
        m2.push('?');
    }

    // reference outlives its referent: E0597
    #[cfg(scope)]
    {
        let r;
        {
            let x = 5;
            r = &x;
        }
        println!("r = {}", r);
    }
}
```

```sh
rustc --edition 2021 borrows.rs -o borrows && ./borrows
```

```output
two-phase  : [10, 20, 2]
shared     : hi
after push : hi!
```

- **two-phase borrow**: `v.push(v.len())` compiles; the `&mut v` for `push` is only activated after the argument is evaluated
- **non-lexical lifetimes**: `r` is still in scope at `s.push('!')`, but its borrow ended at its last use

---

## Two mutable borrows: E0499

```sh
rustc --edition 2021 --cfg mutmut borrows.rs -o borrows_bad
```

```output
error[E0499]: cannot borrow `s` as mutable more than once at a time
  --> borrows.rs:20:18
   |
19 |         let m1 = &mut s;
   |                  ------ first mutable borrow occurs here
20 |         let m2 = &mut s;
   |                  ^^^^^^ second mutable borrow occurs here
21 |         m1.push('?');
   |         -- first borrow later used here

error: aborting due to previous error

For more information about this error, try `rustc --explain E0499`.
```

The later use of `m1` (line 21) is what keeps the first borrow alive. Without it, this would compile.

---

## A reference outlives its value: E0597

```sh
rustc --edition 2021 --cfg scope borrows.rs -o borrows_bad
```

```output
error[E0597]: `x` does not live long enough
  --> borrows.rs:31:17
   |
30 |             let x = 5;
   |                 - binding `x` declared here
31 |             r = &x;
   |                 ^^ borrowed value does not live long enough
32 |         }
   |         - `x` dropped here while still borrowed
33 |         println!("r = {}", r);
   |                            - borrow later used here

error: aborting due to previous error

For more information about this error, try `rustc --explain E0597`.
```

A lifetime is the region where a reference must stay valid: the borrow of `x` must last until the `println!`, but `x` ends at the brace.

---

## Lifetime parameters

The example from The Rust Programming Language, chapter 10.3.

```rust longest.rs
// rust02: lifetime parameters. The example is the one from The Rust
// Programming Language, chapter 10.3. Build with --cfg nolife or --cfg short.
#[cfg(not(nolife))]
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() { x } else { y }
}

#[cfg(nolife)]
fn longest(x: &str, y: &str) -> &str {
    if x.len() > y.len() { x } else { y }
}

fn main() {
    let s1 = String::from("long string is long");
    {
        let s2 = String::from("xyz");
        let result = longest(s1.as_str(), s2.as_str());
        println!("inside : {}", result);
    }

    #[cfg(short)]
    {
        let result;
        {
            let s2 = String::from("xyz");
            result = longest(s1.as_str(), s2.as_str());
        }
        println!("outside: {}", result);
    }
}
```

```sh
rustc --edition 2021 longest.rs -o longest && ./longest
rustc --edition 2021 --cfg nolife longest.rs -o longest_bad
```

```output
inside : long string is long
error[E0106]: missing lifetime specifier
 --> longest.rs:9:33
  |
9 | fn longest(x: &str, y: &str) -> &str {
  |               ----     ----     ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `x` or `y`
help: consider introducing a named lifetime parameter
  |
9 | fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
  |           ++++     ++          ++          ++

error: aborting due to previous error

For more information about this error, try `rustc --explain E0106`.
```

Without `'a`, the signature does not say whether the result borrows from `x` or `y`, and rustc checks each function from its signature alone. It proposes the fix itself.

---

## The result may not outlive the shorter input

```sh
rustc --edition 2021 --cfg short longest.rs -o longest_bad
```

```output
error[E0597]: `s2` does not live long enough
  --> longest.rs:26:43
   |
25 |             let s2 = String::from("xyz");
   |                 -- binding `s2` declared here
26 |             result = longest(s1.as_str(), s2.as_str());
   |                                           ^^ borrowed value does not live long enough
27 |         }
   |         - `s2` dropped here while still borrowed
28 |         println!("outside: {}", result);
   |                                 ------ borrow later used here

error: aborting due to previous error

For more information about this error, try `rustc --explain E0597`.
```

At run time the result would be `s1`, but the signature says it could be either input, so it may not outlive `s2`. `'a` does not make anything live longer; it is a constraint.

---

## A struct that holds a reference

```rust parser.rs
// rust02: a struct that holds a reference, and elided lifetimes on its methods.
// Build with --cfg early to drop the input while a token still borrows it.
struct Parser<'a> {
    input: &'a str,
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(input: &'a str) -> Self {
        Parser { input, pos: 0 }
    }

    // The returned &str borrows from the input ('a), not from the parser.
    fn next_word(&mut self) -> Option<&'a str> {
        let rest = &self.input[self.pos..];
        let rest_trim = rest.trim_start();
        if rest_trim.is_empty() {
            return None;
        }
        let start = self.pos + (rest.len() - rest_trim.len());
        let len = rest_trim.find(' ').unwrap_or(rest_trim.len());
        self.pos = start + len;
        Some(&self.input[start..start + len])
    }
}

// Elided: one input lifetime, so the output gets it.
fn first_word(s: &str) -> &str {
    s.split(' ').next().unwrap_or("")
}

fn main() {
    let text = String::from("move borrow drop");
    let words: Vec<&str>;
    {
        let mut p = Parser::new(&text);
        let mut v = Vec::new();
        while let Some(w) = p.next_word() {
            v.push(w);
        }
        words = v; // the parser is gone; the words still borrow `text`
    }
    println!("words: {:?}", words);
    println!("first: {}", first_word(&text));

    #[cfg(early)]
    {
        let w;
        {
            let owned = String::from("short lived");
            let mut p = Parser::new(&owned);
            w = p.next_word();
        }
        println!("{:?}", w);
    }
}
```

---

## Words borrow from the text, not the parser

```sh
rustc --edition 2021 parser.rs -o parser && ./parser
rustc --edition 2021 --cfg early parser.rs -o parser_bad
```

```output
words: ["move", "borrow", "drop"]
first: move
error[E0597]: `owned` does not live long enough
  --> parser.rs:51:37
   |
50 |             let owned = String::from("short lived");
   |                 ----- binding `owned` declared here
51 |             let mut p = Parser::new(&owned);
   |                                     ^^^^^^ borrowed value does not live long enough
52 |             w = p.next_word();
53 |         }
   |         - `owned` dropped here while still borrowed
54 |         println!("{:?}", w);
   |                          - borrow later used here

error: aborting due to previous error

For more information about this error, try `rustc --explain E0597`.
```

- `next_word` returns `Option<&'a str>`: the words outlive the parser, because they borrow `text`
- with plain elision (rule three: `&mut self`) they would borrow from the parser instead
- `first_word` needs no annotation: one input lifetime goes to the output (rule two)
- the `early` build: rustc follows the borrow from `w` through `Parser<'a>` back to `owned`

---

## Disjoint borrows

```rust split.rs
// rust02: borrowing disjoint parts. Fields are tracked separately;
// slice elements are not, so use split_at_mut. Build with --cfg oops for E0499.
struct Stats {
    hits: u32,
    misses: u32,
}

fn main() {
    let mut st = Stats { hits: 0, misses: 0 };
    let h = &mut st.hits;
    let m = &mut st.misses; // a different field: allowed
    *h += 3;
    *m += 1;
    println!("hits {} misses {}", st.hits, st.misses);

    let mut a = [1, 2, 3, 4, 5, 6];
    #[cfg(oops)]
    {
        let x = &mut a[0];
        let y = &mut a[5];
        std::mem::swap(x, y);
    }
    let (left, right) = a.split_at_mut(3);
    std::mem::swap(&mut left[0], &mut right[2]);
    println!("{:?}", a);
}
```

```sh
rustc --edition 2021 split.rs -o split && ./split
rustc --edition 2021 --cfg oops split.rs -o split_bad
```

```output
hits 3 misses 1
[6, 2, 3, 4, 5, 1]
error[E0499]: cannot borrow `a[_]` as mutable more than once at a time
  --> split.rs:20:17
   |
19 |         let x = &mut a[0];
   |                 --------- first mutable borrow occurs here
20 |         let y = &mut a[5];
   |                 ^^^^^^^^^ second mutable borrow occurs here
21 |         std::mem::swap(x, y);
   |                        - first borrow later used here
   |
   = help: consider using `.split_at_mut(position)` or similar method to obtain two mutable non-overlapping sub-slices
   = help: consider using `.swap(index_1, index_2)` to swap elements at the specified indices

error: aborting due to previous error

For more information about this error, try `rustc --explain E0499`.
```

- two `&mut` to **different fields** of a struct are fine
- array elements are not tracked separately: `a[0]` and `a[5]` fail with E0499 (indices are run-time values)
- `split_at_mut` gives two non-overlapping slices; rustc suggests it, and `.swap()`

---

## RefCell: the same rule, checked at run time

```rust refcell.rs
// rust02: RefCell moves the borrow check to run time. Breaking the rule panics.
use std::cell::RefCell;

fn main() {
    let v = RefCell::new(vec![1, 2, 3]);
    {
        let r = v.borrow();
        println!("borrowed: {:?}", *r);
    } // shared borrow released here
    v.borrow_mut().push(4);
    println!("after push: {:?}", v.borrow());

    let r = v.borrow();
    println!("len while borrowed: {}", r.len());
    v.borrow_mut().push(5); // a shared borrow is still alive: panics
    println!("never printed {}", r.len());
}
```

```sh
rustc --edition 2021 refcell.rs -o refcell && ./refcell
```

```output
borrowed: [1, 2, 3]
after push: [1, 2, 3, 4]
len while borrowed: 4
thread 'main' panicked at refcell.rs:15:7:
already borrowed: BorrowMutError
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

`borrow_mut()` while the shared borrow `r` is alive panics with `BorrowMutError`: a clear crash instead of silent memory corruption.

---

## Cheat sheet

- `&T`: shared, as many as you like, value cannot change; `&mut T`: exclusive. **Never both at once**
- that rule rejects iterator invalidation (E0502) and lets the optimizer assume no aliasing
- a borrow lasts until its **last use**, not the closing brace; two-phase borrows allow `v.push(v.len())`
- to change a collection you are reading: loop over indices, collect first, or build a new one
- a reference may not outlive its value (E0597); return owned values instead of references to locals
- lifetime parameters describe relationships; they never make a value live longer
- elision: one input lifetime goes to the output; with `&self`/`&mut self`, self's lifetime does
- struct fields can be borrowed separately; slice elements need `split_at_mut`
- `RefCell` moves the check to run time and panics on a violation

Next: **rust03**, enums and pattern matching.
