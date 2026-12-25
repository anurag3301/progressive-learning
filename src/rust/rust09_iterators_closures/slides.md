<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

Linux with rustc, Python 3 and binutils (`objdump`). These outputs come from a small VPS: Ubuntu 24.04, **rustc 1.75**, x86-64, 2 vCPU Xeon E5-2680 v4. No crates, only the standard library.

```sh
rustc --version
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

---

## An iterator is one method

- `Countdown` implements only `next`; `filter`, `sum` and `zip` are provided by the trait.
- A `for` loop is `into_iter` plus a loop over `next` (simplified here).
- `MyMap` is a hand-written adapter: a struct with the inner iterator and the closure. 16 bytes, no allocation.

```rust by_hand.rs
// by_hand.rs: an iterator and an adapter, written by hand (rust09).
struct Countdown {
    left: u32,
}

impl Iterator for Countdown {
    type Item = u32;
    fn next(&mut self) -> Option<u32> {
        if self.left == 0 {
            return None;
        }
        self.left -= 1;
        Some(self.left + 1)
    }
}

// An adapter is a struct that owns another iterator and a closure.
struct MyMap<I, F> {
    inner: I,
    f: F,
}

impl<I: Iterator, B, F: FnMut(I::Item) -> B> Iterator for MyMap<I, F> {
    type Item = B;
    fn next(&mut self) -> Option<B> {
        match self.inner.next() {
            Some(x) => Some((self.f)(x)),
            None => None,
        }
    }
}

fn main() {
    for n in (Countdown { left: 3 }) {
        println!("for:   {n}");
    }

    // what the for loop turns into (simplified)
    let mut it = IntoIterator::into_iter(Countdown { left: 3 });
    while let Some(n) = it.next() {
        println!("while: {n}");
    }

    // next() is the only method we wrote; the rest are provided by the trait
    let total: u32 = Countdown { left: 4 }.filter(|n| n % 2 == 0).sum();
    println!("sum of even: {total}");
    let pairs: Vec<_> = Countdown { left: 3 }.zip("abc".chars()).collect();
    println!("zip: {pairs:?}");

    let k = 10;
    let mine = MyMap { inner: Countdown { left: 3 }, f: |n| n * k };
    println!("size of MyMap: {} bytes", std::mem::size_of_val(&mine));
    println!("MyMap: {:?}", mine.collect::<Vec<_>>());
}
```

```sh
rustc -O --edition 2021 by_hand.rs
./by_hand
```

```output
for:   3
for:   2
for:   1
while: 3
while: 2
while: 1
sum of even: 6
zip: [(3, 'a'), (2, 'b'), (1, 'c')]
size of MyMap: 16 bytes
MyMap: [30, 20, 10]
```

---

## Adapters are lazy

- Nothing runs before `collect` asks for items.
- Each item goes through the whole chain before the next one starts; 5 and 6 are never touched.
- An endless range works, as long as somebody stops asking.

```rust lazy.rs
// lazy.rs: adapters do nothing until something asks for an item (rust09).
fn main() {
    let v = vec![1, 2, 3, 4, 5, 6];

    println!("build the chain");
    let it = v
        .iter()
        .filter(|x| { println!("  filter {x}"); *x % 2 == 0 })
        .map(|x| { println!("  map    {x}"); x * x })
        .take(2);
    println!("chain built, nothing has run yet");

    let out: Vec<i32> = it.collect();
    println!("collected {out:?}");

    // an endless range is fine, as long as somebody stops asking
    let first = (1u64..).map(|n| n * n).find(|sq| sq % 7 == 4);
    println!("first square with remainder 4 mod 7: {first:?}");

    v.iter().map(|x| println!("never printed {x}")); // warning: unused `Map`
}
```

```sh
rustc -O --edition 2021 lazy.rs
./lazy
```

```output
build the chain
chain built, nothing has run yet
  filter 1
  filter 2
  map    2
  filter 3
  filter 4
  map    4
collected [4, 16]
first square with remainder 4 mod 7: Some(4)
```

---

## The compiler warns about unused chains

(trimmed: only the first of the two warnings.) A `map` that nobody consumes does nothing.

```sh
rustc -O --edition 2021 lazy.rs
```

```output
warning: unused `Map` that must be used
  --> lazy.rs:20:5
   |
20 |     v.iter().map(|x| println!("never printed {x}")); // warning: unused `Map`
   |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
   |
   = note: iterators are lazy and do nothing unless consumed
   = note: `#[warn(unused_must_use)]` on by default
help: use `let _ = ...` to ignore the resulting value
   |
20 |     let _ = v.iter().map(|x| println!("never printed {x}")); // warning: unused `Map`
```

---

## What a closure is

- `|x| x + n` behaves like the hand-written struct `AddN`.
- `Fn` reads its captures, `FnMut` changes them, `FnOnce` gives one away.
- A closure is as big as what it captured: 0 bytes for nothing, 8 for a borrow, 24 for a moved `String`.

```rust closures.rs
// closures.rs: what a closure is, and Fn / FnMut / FnOnce (rust09).
use std::mem::size_of_val;

fn call_fn(f: impl Fn(i32) -> i32) -> i32 { f(1) + f(2) }
fn call_fn_mut(mut f: impl FnMut(i32)) { f(1); f(2); }
fn call_fn_once(f: impl FnOnce() -> String) -> String { f() }

// the same thing as |x| x + n, written by hand
struct AddN<'a> { n: &'a i32 }
impl AddN<'_> {
    fn call(&self, x: i32) -> i32 { x + *self.n }
}

fn adder(n: i32) -> impl Fn(i32) -> i32 { move |x| x + n }

fn pipeline() -> Vec<Box<dyn Fn(i32) -> i32>> {
    vec![Box::new(|x| x + 1), Box::new(|x| x * 10), Box::new(adder(5))]
}

fn main() {
    let n = 10;
    let add = |x| x + n;                    // reads n: borrows it. Fn
    println!("closure {}, by hand {}", add(1), AddN { n: &n }.call(1));
    println!("Fn:     {}", call_fn(add));

    let mut total = 0;
    call_fn_mut(|x| total += x);            // changes total: &mut. FnMut
    println!("FnMut:  total = {total}");

    let name = String::from("ferris");
    let give = || name;                     // moves name out. FnOnce
    println!("FnOnce: {}", call_fn_once(give));

    // the size of a closure is the size of what it captured
    let (a, s) = (7i64, String::from("text"));
    println!("captures nothing:       {} bytes", size_of_val(&|x: i32| x + 1));
    println!("borrows an i64:         {} bytes", size_of_val(&|| a + 1));
    println!("moves an i64:           {} bytes", size_of_val(&move || a + 1));
    println!("borrows a String:       {} bytes", size_of_val(&|| s.len()));
    let owns = move || s.len();
    println!("moves a String:         {} bytes", size_of_val(&owns));
    println!("still callable twice:   {} {}", owns(), owns());   // move, and still Fn

    let r = pipeline().iter().fold(1, |acc, f| f(acc));
    println!("boxed pipeline(1):      {r}");
}
```

```sh
rustc -O --edition 2021 closures.rs
./closures
```

```output
closure 11, by hand 11
Fn:     23
FnMut:  total = 3
FnOnce: ferris
captures nothing:       0 bytes
borrows an i64:         8 bytes
moves an i64:           8 bytes
borrows a String:       8 bytes
moves a String:         24 bytes
still callable twice:   4 4
boxed pipeline(1):      25
```

---

## Error: moved out of an Fn closure

`twice` calls its closure two times, but this closure gives `name` away. Fix: `name.clone()`, or take `impl FnOnce` and call it once.

```rust bad_once.rs
// bad_once.rs: a closure that gives away its capture can run only once (rust09).
fn twice(f: impl Fn() -> String) -> String {
    f() + &f()
}

fn main() {
    let name = String::from("ferris");
    println!("{}", twice(|| name));
}
```

```sh
rustc --edition 2021 bad_once.rs
```

```output
error[E0507]: cannot move out of `name`, a captured variable in an `Fn` closure
 --> bad_once.rs:8:29
  |
7 |     let name = String::from("ferris");
  |         ---- captured outer variable
8 |     println!("{}", twice(|| name));
  |                          -- ^^^^ move occurs because `name` has type `String`, which does not implement the `Copy` trait
  |                          |
  |                          captured by this `Fn` closure

error: aborting due to previous error

For more information about this error, try `rustc --explain E0507`.
```

---

## Error: closure may outlive the function

The thread could outlive `data`, so a borrowing closure is refused. The compiler suggests the fix: `move`.

```rust bad_thread.rs
// bad_thread.rs: a closure that borrows a local cannot outlive it (rust09).
use std::thread;

fn main() {
    let data = vec![1, 2, 3];
    let h = thread::spawn(|| println!("{}", data.len()));
    h.join().unwrap();
}
```

```sh
rustc --edition 2021 bad_thread.rs
```

```output
error[E0373]: closure may outlive the current function, but it borrows `data`, which is owned by the current function
 --> bad_thread.rs:6:27
  |
6 |     let h = thread::spawn(|| println!("{}", data.len()));
  |                           ^^                ---- `data` is borrowed here
  |                           |
  |                           may outlive borrowed value `data`
  |
note: function requires argument type to outlive `'static`
 --> bad_thread.rs:6:13
  |
6 |     let h = thread::spawn(|| println!("{}", data.len()));
  |             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
help: to force the closure to take ownership of `data` (and any other referenced variables), use the `move` keyword
  |
6 |     let h = thread::spawn(move || println!("{}", data.len()));
  |                           ++++

error: aborting due to previous error

For more information about this error, try `rustc --explain E0373`.
```

---

## iter, iter_mut, into_iter and collect

- `iter` lends `&T`, `iter_mut` lends `&mut T`, `into_iter` consumes the vector.
- `collect` builds what you ask for. Into a `Result`, it stops at the first error.

```rust collect.rs
// collect.rs: three ways to iterate, and collect into almost anything (rust09).
use std::collections::BTreeMap;

fn parse_all(text: &str) -> Result<Vec<i32>, std::num::ParseIntError> {
    text.split(',').map(|s| s.trim().parse::<i32>()).collect()
}

fn main() {
    let mut words = vec![String::from("one"), String::from("two"), String::from("three")];

    let lens: Vec<usize> = words.iter().map(|w| w.len()).collect();   // &String
    println!("iter:      {lens:?}");
    words.iter_mut().for_each(|w| w.push('!'));                       // &mut String
    println!("iter_mut:  {words:?}");
    let joined: String = words.into_iter().collect();                 // String, by value
    println!("into_iter: {joined}");                                  // words is gone now

    let mut count: BTreeMap<char, u32> = BTreeMap::new();
    "hello".chars().for_each(|c| *count.entry(c).or_insert(0) += 1);
    println!("counts:    {count:?}");

    println!("good:      {:?}", parse_all("1, 2, 3"));
    println!("bad:       {:?}", parse_all("1, x, 3"));
}
```

```sh
rustc -O --edition 2021 collect.rs
./collect
```

```output
iter:      [3, 3, 5]
iter_mut:  ["one!", "two!", "three!"]
into_iter: one!two!three!
counts:    {'e': 1, 'h': 1, 'l': 2, 'o': 1}
good:      Ok([1, 2, 3])
bad:       Err(ParseIntError { kind: InvalidDigit })
```

---

## Zero cost: chain and loop in assembly

- `sum_chain` and `sum_loop` have the same instructions: 53 each, 26 of them on vector registers.
- In this listing, `dot_index` keeps a bounds check in its loop, and `dot_zip` has none.

```rust sums.rs
// sums.rs: the same work as a chain and as loops, for comparing assembly (rust09).
#[no_mangle]
#[inline(never)]
pub fn sum_chain(v: &[u32]) -> u32 {
    v.iter().filter(|x| *x % 2 == 0).map(|x| x.wrapping_mul(3)).fold(0, u32::wrapping_add)
}

#[no_mangle]
#[inline(never)]
pub fn sum_loop(v: &[u32]) -> u32 {
    let mut total = 0u32;
    for i in 0..v.len() {
        if v[i] % 2 == 0 {
            total = total.wrapping_add(v[i].wrapping_mul(3));
        }
    }
    total
}

#[no_mangle]
#[inline(never)]
pub fn dot_index(a: &[u32], b: &[u32]) -> u32 {
    let mut total = 0u32;
    for i in 0..a.len() {
        total = total.wrapping_add(a[i].wrapping_mul(b[i])); // b[i] may be out of bounds
    }
    total
}

#[no_mangle]
#[inline(never)]
pub fn dot_zip(a: &[u32], b: &[u32]) -> u32 {
    a.iter().zip(b).fold(0, |t, (x, y)| t.wrapping_add(x.wrapping_mul(*y)))
}
```

```python asm.py
# asm.py: print or compare functions from a rustc assembly file (rust09).
# usage: python3 asm.py <file.s> stats | show <fn>
import collections
import re
import sys

funcs, name = {}, None
for line in open(sys.argv[1]):
    line = line.rstrip()
    m = re.match(r"^(\w+):$", line)
    if m:
        name = m.group(1)
        funcs[name] = []
    elif line.startswith(".Lfunc_end"):
        name = None
    elif name and line.strip() and not re.match(r"^\s+\.", line):
        funcs[name].append(line.expandtabs(8))


def ops(body):
    return [l.split()[0] for l in body if not l.endswith(":")]


if sys.argv[2] == "show":
    print("\n".join([sys.argv[3] + ":"] + funcs[sys.argv[3]]))
else:
    for f, body in funcs.items():
        o = ops(body)
        simd = sum("xmm" in l for l in body)
        panics = sum("panic_bounds_check" in l for l in body)
        print(f"{f:<10} {len(o):>3} instructions, {simd:>2} use xmm registers, bounds-check panics: {panics}")
    a, b = collections.Counter(ops(funcs["sum_chain"])), collections.Counter(ops(funcs["sum_loop"]))
    print("sum_chain and sum_loop: same instruction counts by name:", a == b)
```

```sh
rustc -O --edition 2021 --crate-type=lib --emit=asm sums.rs
python3 asm.py sums.s stats
```

```output
sum_chain   53 instructions, 26 use xmm registers, bounds-check panics: 0
sum_loop    53 instructions, 26 use xmm registers, bounds-check panics: 0
dot_index   23 instructions,  0 use xmm registers, bounds-check panics: 1
dot_zip     55 instructions, 28 use xmm registers, bounds-check panics: 0
sum_chain and sum_loop: same instruction counts by name: True
```

---

## Benchmark

- Measured on a small VPS, best of 200 runs; small differences are noise.
- The chain and the loop are equally fast. Behind `dyn`, each item costs an indirect call: about three times slower.

```rust bench.rs
// bench.rs: time the four functions of sums.rs, and one boxed version (rust09).
#[path = "sums.rs"]
mod sums;
use std::hint::black_box;
use std::time::Instant;

// the same chain behind dyn: one indirect call per item
fn sum_dyn(v: &[u32]) -> u32 {
    let it: Box<dyn Iterator<Item = u32> + '_> =
        Box::new(v.iter().filter(|x| *x % 2 == 0).map(|x| x.wrapping_mul(3)));
    let mut total = 0u32;
    for x in it {
        total = total.wrapping_add(x);
    }
    total
}

fn time(name: &str, n: usize, mut f: impl FnMut() -> u32) {
    let mut best = f64::MAX;
    let mut r = 0;
    for _ in 0..200 {
        let t = Instant::now();
        r = black_box(f());
        best = best.min(t.elapsed().as_nanos() as f64);
    }
    println!("{name:<10} {:>6.2} ns per item  (result {r})", best / n as f64);
}

fn main() {
    let n = 100_000usize;
    let v: Vec<u32> = (0..n as u32).map(|i| i.wrapping_mul(2654435761) >> 7).collect();
    let w: Vec<u32> = v.iter().rev().copied().collect();
    time("sum_loop", n, || sums::sum_loop(black_box(&v)));
    time("sum_chain", n, || sums::sum_chain(black_box(&v)));
    time("sum_dyn", n, || sum_dyn(black_box(&v)));
    time("dot_index", n, || sums::dot_index(black_box(&v), black_box(&w)));
    time("dot_zip", n, || sums::dot_zip(black_box(&v), black_box(&w)));
}
```

```sh
rustc -O --edition 2021 bench.rs
./bench
```

```output
sum_loop     0.39 ns per item  (result 3849915462)
sum_chain    0.47 ns per item  (result 3849915462)
sum_dyn      1.39 ns per item  (result 3849915462)
dot_index    0.76 ns per item  (result 1948460954)
dot_zip      0.76 ns per item  (result 1948460954)
```

---

## Look at the binary you measured

- `dot_index` is as fast as `dot_zip`: in the final binary both are vectorized (16 lines with `ymm` registers each).
- The bounds check now runs once, before the loop. The separate assembly listing did not show that.

```sh
rustc -O -C target-cpu=x86-64-v3 --edition 2021 bench.rs -o bench_v3
./bench_v3
objdump -d --disassemble=dot_index bench_v3 | grep -c ymm
objdump -d --disassemble=dot_zip bench_v3 | grep -c ymm
```

```output
sum_loop     0.34 ns per item  (result 3849915462)
sum_chain    0.36 ns per item  (result 3849915462)
sum_dyn      2.11 ns per item  (result 3849915462)
dot_index    0.33 ns per item  (result 1948460954)
dot_zip      0.33 ns per item  (result 1948460954)
```

```output
16
16
```

---

## Debug builds are different

Without optimization nothing is inlined, and the chain is about twice as slow as the loop. Judge speed only with `-O` (or `cargo build --release`).

```sh
rustc --edition 2021 bench.rs -o bench_debug
./bench_debug
```

```output
sum_loop    13.39 ns per item  (result 3849915462)
sum_chain   25.86 ns per item  (result 3849915462)
sum_dyn     29.30 ns per item  (result 3849915462)
dot_index    9.43 ns per item  (result 1948460954)
dot_zip     14.64 ns per item  (result 1948460954)
```

---

## Cheat sheet

- Implement `next`, get `map`, `filter`, `zip`, `sum`, `fold`... for free.
- Adapters are lazy: end the chain with `collect`, `sum`, `for_each` or a `for` loop.
- `for x in &v` borrows; `for x in v` consumes.
- Take `impl FnOnce` if you call it once, `impl FnMut` if you call it repeatedly, `impl Fn` if you must share it.
- `move` decides how captures get in; the body decides which `Fn` trait you get.
- `collect::<Result<Vec<_>, _>>()` stops at the first error.
- `zip` instead of two indexes: no bounds check to remove.
- `Box<dyn Iterator>` costs an indirect call per item.

Next: **rust10_async_basics**, Rust
