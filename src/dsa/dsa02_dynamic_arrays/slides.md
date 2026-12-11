<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` (no Cargo, no crates; these outputs are from **rustc 1.75** on Ubuntu 24.04, glibc malloc) and `strace` for one slide.

```sh
rustc --version
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

`myvec.rs` includes a small shared tracer with `#[path = "../../_common/trace.rs"]`, so keep this layout:

```sh
mkdir -p course/_common course/dsa02/demo
cd course/dsa02/demo      # put trace.rs in course/_common, the .rs files of the next slides here
```

---

## The shared tracer

Every traced step prints one `TRACE {json}` line (the video's animations replay them). It is silent when `NO_TRACE` is set.

```rust ../../_common/trace.rs
//! Trace output for DSA demos: one `TRACE {json}` line per step, replayed by
//! algo.py in the video. Include it from a demo with
//!
//!     #[path = "../../_common/trace.rs"]
//!     mod trace;
//!     use trace::Tracer;
//!
//! A Tracer is a no-op unless enabled, so the same code is benchmarked silently.
#![allow(dead_code)]

pub struct Tracer {
    pub on: bool,
}

impl Tracer {
    pub fn new() -> Self {
        Tracer { on: std::env::var_os("NO_TRACE").is_none() }
    }
    pub fn off() -> Self {
        Tracer { on: false }
    }
    fn emit(&self, body: String) {
        if self.on {
            println!("TRACE {{{}}}", body);
        }
    }
    /// compared slots i and j (j is optional for "looked at i")
    pub fn cmp(&self, i: usize, j: usize) {
        self.emit(format!("\"op\":\"cmp\",\"i\":{},\"j\":{}", i, j));
    }
    pub fn look(&self, i: usize) {
        self.emit(format!("\"op\":\"cmp\",\"i\":{}", i));
    }
    pub fn swap(&self, i: usize, j: usize) {
        self.emit(format!("\"op\":\"swap\",\"i\":{},\"j\":{}", i, j));
    }
    pub fn set<V: std::fmt::Display>(&self, i: usize, v: V) {
        self.emit(format!("\"op\":\"set\",\"i\":{},\"v\":{}", i, v));
    }
    /// a named index (lo, hi, i, j, top, head...) now points at slot i
    pub fn ptr(&self, name: &str, i: usize) {
        self.emit(format!("\"op\":\"ptr\",\"name\":\"{}\",\"i\":{}", name, i));
    }
    /// tag: done | pivot | active | dim | base
    pub fn mark(&self, i: usize, tag: &str) {
        self.emit(format!("\"op\":\"mark\",\"i\":{},\"tag\":\"{}\"", i, tag));
    }
    pub fn note(&self, text: &str) {
        self.emit(format!("\"op\":\"note\",\"text\":\"{}\"", text.replace('"', "'")));
    }
}
```

---

## MyVec: pointer, length, capacity

A dynamic array from scratch, with three growth policies and counters for grows and copies.

```rust myvec.rs
// dsa02: a dynamic array from scratch (std only), with a trace of every write.
//   ./myvec trace   the animated run: 13 pushes, every grow and copy traced
//   ./myvec cost    the cost of each push, and copy counts for three growth policies
//   ./myvec time    timing at scale (NO_TRACE is implied), against std Vec
#[path = "../../_common/trace.rs"]
mod trace;
use trace::Tracer;

use std::alloc::{alloc, dealloc, handle_alloc_error, Layout};
use std::hint::black_box;
use std::ptr;
use std::time::Instant;

#[derive(Clone, Copy)]
enum Policy {
    Double,      // like std Vec: cap * 2 (minimum 4)
    Half,        // cap * 1.5
    Add(usize),  // cap + k: a constant step
}

fn next_cap(cap: usize, p: Policy) -> usize {
    match p {
        Policy::Double => (cap * 2).max(4),
        Policy::Half => (cap + cap / 2).max(4),
        Policy::Add(k) => cap + k,
    }
}

struct MyVec<T> {
    ptr: *mut T,
    len: usize,
    cap: usize,
    policy: Policy,
    copies: usize,   // elements moved to a new buffer
    grows: usize,
    tr: Tracer,
}

impl<T: Copy + std::fmt::Display> MyVec<T> {
    fn new(policy: Policy, tr: Tracer) -> Self {
        MyVec { ptr: ptr::null_mut(), len: 0, cap: 0, policy, copies: 0, grows: 0, tr }
    }

    fn grow(&mut self) {
        let new_cap = next_cap(self.cap, self.policy);
        let layout = Layout::array::<T>(new_cap).unwrap();
        let new_ptr = unsafe { alloc(layout) } as *mut T;     // 1. a bigger buffer
        if new_ptr.is_null() {
            handle_alloc_error(layout);
        }
        if self.tr.on {   // Tracer formats its line before checking, so guard it
            self.tr.note(&format!("full: grow {} -> {}", self.cap, new_cap));
        }
        for i in 0..self.len {                                 // 2. copy every element
            unsafe { ptr::write(new_ptr.add(i), ptr::read(self.ptr.add(i))) };
            if self.tr.on {
                self.tr.look(i);
                self.tr.set(i, unsafe { *new_ptr.add(i) });
            }
        }
        self.copies += self.len;
        if self.cap > 0 {                                      // 3. free the old one
            unsafe { dealloc(self.ptr as *mut u8, Layout::array::<T>(self.cap).unwrap()) };
        }
        self.ptr = new_ptr;
        self.cap = new_cap;
        self.grows += 1;
    }

    fn push(&mut self, v: T) {
        if self.len == self.cap {
            self.grow();
        }
        unsafe { ptr::write(self.ptr.add(self.len), v) };
        if self.tr.on {
            self.tr.set(self.len, v);
        }
        self.len += 1;
    }

    fn get(&self, i: usize) -> Option<T> {
        if i < self.len { Some(unsafe { *self.ptr.add(i) }) } else { None }
    }
}

impl<T> Drop for MyVec<T> {
    fn drop(&mut self) {
        if self.cap > 0 {
            unsafe { dealloc(self.ptr as *mut u8, Layout::array::<T>(self.cap).unwrap()) };
        }
    }
}

// copies made by n pushes under a policy, counted without allocating
fn count_copies(n: usize, p: Policy) -> (usize, usize) {
    let (mut cap, mut copies, mut grows) = (0usize, 0usize, 0usize);
    for len in 0..n {
        if len == cap {
            copies += len;
            cap = next_cap(cap, p);
            grows += 1;
        }
    }
    (copies, grows)
}

fn per_push_ns<F: FnMut(usize)>(n: usize, mut f: F) -> f64 {
    let mut best = f64::MAX;
    for _ in 0..3 {
        let t = Instant::now();
        f(n);
        best = best.min(t.elapsed().as_nanos() as f64 / n as f64);
    }
    best
}

fn main() {
    let mode = std::env::args().nth(1).unwrap_or_default();
    if mode == "trace" {
        let vals = [31, 41, 59, 26, 53, 58, 97, 93, 23, 84, 62, 64, 33];
        let mut v = MyVec::new(Policy::Double, Tracer::new());
        for x in vals {
            v.push(x);
        }
        println!("pushes {}  len {}  cap {}  grows {}  copies {}  v[12] = {}",
                 vals.len(), v.len, v.cap, v.grows, v.copies, v.get(12).unwrap());
    } else if mode == "cost" {
        let mut v = MyVec::new(Policy::Double, Tracer::off());
        let mut total = 0;
        let mut line = String::new();
        for k in 1..=40u32 {
            let before = v.copies;
            v.push(k);
            let cost = 1 + v.copies - before;            // one write + copies
            total += cost;
            line += &format!("{} ", cost);
        }
        println!("cost of push 1..40: {}", line.trim_end());
        println!("total {}  average {:.2} per push", total, total as f64 / 40.0);
        println!("{:>9} {:>22} {:>22} {:>22}", "n", "x2 copies (grows)", "x1.5 copies (grows)", "+16 copies (grows)");
        for n in [1_000usize, 10_000, 100_000, 1_000_000] {
            let f = |p| { let (c, g) = count_copies(n, p); format!("{} ({})", c, g) };
            println!("{:>9} {:>22} {:>22} {:>22}", n, f(Policy::Double), f(Policy::Half), f(Policy::Add(16)));
        }
    } else if mode == "time" {
        let n = 10_000_000;
        println!("ns per push, {} pushes of u32, best of 3", n);
        let std_new = per_push_ns(n, |n| {
            let mut v = Vec::new();
            for i in 0..n { v.push(i as u32); }
            black_box(&v);
        });
        let std_cap = per_push_ns(n, |n| {
            let mut v = Vec::with_capacity(n);
            for i in 0..n { v.push(i as u32); }
            black_box(&v);
        });
        let mine = per_push_ns(n, |n| {
            let mut v = MyVec::new(Policy::Double, Tracer::off());
            for i in 0..n { v.push(i as u32); }
            black_box(v.get(n - 1));
        });
        println!("  std Vec::new            {:.2}", std_new);
        println!("  std Vec::with_capacity  {:.2}", std_cap);
        println!("  MyVec, x2               {:.2}", mine);
        let m = 200_000;
        let add = per_push_ns(m, |n| {
            let mut v = MyVec::new(Policy::Add(16), Tracer::off());
            for i in 0..n { v.push(i as u32); }
            black_box(v.get(n - 1));
        });
        let dbl = per_push_ns(m, |n| {
            let mut v = MyVec::new(Policy::Double, Tracer::off());
            for i in 0..n { v.push(i as u32); }
            black_box(v.get(n - 1));
        });
        println!("ns per push, {} pushes", m);
        println!("  MyVec, x2               {:.2}", dbl);
        println!("  MyVec, +16              {:.2}", add);
    }
}
```

---

## 13 pushes, traced

```sh
mkdir -p out
rustc -O --edition 2021 myvec.rs -o myvec 2>&1
./myvec trace > out/trace.txt
tail -1 out/trace.txt
```

```output
pushes 13  len 13  cap 16  grows 3  copies 12  v[12] = 33
```

- grows 0 → 4 → 8 → 16: **3 grows**, and 4 + 8 = **12 copies**
- 3 slots are still free; `out/trace.txt` holds every read and write before this summary line

---

## The cost of every push, and three policies

```sh
./myvec cost | tee out/cost.txt
```

```output
cost of push 1..40: 1 1 1 1 5 1 1 1 9 1 1 1 1 1 1 1 17 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 33 1 1 1 1 1 1 1
total 100  average 2.50 per push
        n      x2 copies (grows)    x1.5 copies (grows)     +16 copies (grows)
     1000               1020 (9)              2131 (15)             31248 (63)
    10000             16380 (13)             24278 (21)          3120000 (625)
   100000            131068 (16)            276515 (27)       312450000 (6250)
  1000000           1048572 (19)           2099747 (32)    31249500000 (62500)
```

- almost every push costs 1; the spikes at pushes 5, 9, 17, 33 copy 4, 8, 16, 32 elements
- 40 pushes cost 100: **amortized O(1)** (with doubling, n pushes cost less than 3n)
- ×1.5 copies about twice as much as ×2, still O(1) amortized
- **+16** copies 31 billion elements for a million pushes: O(n²)

---

## Timing at scale

```sh
NO_TRACE=1 ./myvec time | tee out/time.txt
```

```output
ns per push, 10000000 pushes of u32, best of 3
  std Vec::new            5.96
  std Vec::with_capacity  5.86
  MyVec, x2               17.84
ns per push, 200000 pushes
  MyVec, x2               5.60
  MyVec, +16              6027.43
```

(These timings are from the video's run on a small VPS, 2 vCPU Xeon E5-2680 v4; yours will differ.)

- `Vec::with_capacity` barely beats `Vec::new`: growth is cheap next to the pushes themselves
- a constant step of 16 is about a thousand times slower per push than doubling, already at 200 000 pushes
- our MyVec is about 3× slower than std's Vec at 10 million, which grows with `realloc` (next slides)

---

## What the real Vec does

A counting global allocator logs every `realloc`: sizes, whether the block moved, and how long it took.

```rust stdvec.rs
// dsa02: what the real std Vec does (rustc 1.75). A counting global allocator
// records every realloc: old and new size, whether the address changed, and how long
// it took. std only.
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
use std::time::Instant;

struct Counting;

static ALLOCS: AtomicUsize = AtomicUsize::new(0);
static N: AtomicUsize = AtomicUsize::new(0);
const MAX: usize = 64;
// realloc log: (old bytes, new bytes, moved, nanoseconds); written only by realloc
static mut LOG: [(usize, usize, bool, u128); MAX] = [(0, 0, false, 0); MAX];
static RECORD: AtomicUsize = AtomicUsize::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, l: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Relaxed);
        System.alloc(l)
    }
    unsafe fn dealloc(&self, p: *mut u8, l: Layout) {
        System.dealloc(p, l)
    }
    unsafe fn realloc(&self, p: *mut u8, l: Layout, new: usize) -> *mut u8 {
        let t = Instant::now();
        let q = System.realloc(p, l, new);
        let ns = t.elapsed().as_nanos();
        if RECORD.load(Relaxed) == 1 {
            let k = N.fetch_add(1, Relaxed);
            if k < MAX {
                LOG[k] = (l.size(), new, q != p, ns);
            }
        }
        q
    }
}

#[global_allocator]
static A: Counting = Counting;

fn first_caps<T>(name: &str, make: impl Fn() -> T) {
    let mut v: Vec<T> = Vec::new();
    let mut caps = vec![v.capacity()];
    for _ in 0..20 {
        v.push(make());
        if *caps.last().unwrap() != v.capacity() {
            caps.push(v.capacity());
        }
    }
    println!("{:<14} size {:>4}: capacity {:?}", name, std::mem::size_of::<T>(), caps);
}

fn main() {
    println!("--- capacities while pushing 20 elements");
    first_caps("Vec<u8>", || 0u8);
    first_caps("Vec<u32>", || 0u32);
    first_caps("Vec<[u8;2048]>", || [0u8; 2048]);

    println!("--- reserve, reserve_exact, with_capacity, shrink_to_fit, collect");
    let mut a: Vec<u32> = vec![1, 2, 3, 4];
    let mut b = a.clone();
    a.reserve(1);
    b.reserve_exact(1);
    println!("len 4 cap 4: reserve(1) -> cap {}   reserve_exact(1) -> cap {}", a.capacity(), b.capacity());
    let before = ALLOCS.load(Relaxed);
    let mut c: Vec<u32> = Vec::with_capacity(1000);
    for i in 0..1000 { c.push(i); }
    println!("with_capacity(1000) + 1000 pushes: {} allocation(s), cap {}", ALLOCS.load(Relaxed) - before, c.capacity());
    let mut d: Vec<u32> = Vec::new();
    for i in 0..1000 { d.push(i); }
    println!("1000 pushes from empty: cap {}", d.capacity());
    d.shrink_to_fit();
    println!("after shrink_to_fit:    cap {}", d.capacity());
    let e: Vec<u32> = (0..1000).collect();
    println!("(0..1000).collect():    cap {}", e.capacity());

    println!("--- every realloc while pushing 10 million u32");
    RECORD.store(1, Relaxed);
    let t = Instant::now();
    let mut v: Vec<u32> = Vec::new();
    for i in 0..10_000_000u32 { v.push(i); }
    let total = t.elapsed();
    RECORD.store(0, Relaxed);
    let n = N.load(Relaxed).min(MAX);
    let mut moved = 0;
    for k in 0..n {
        let (o, nw, m, ns) = unsafe { LOG[k] };
        if m { moved += 1; }
        if o >= 64 * 1024 {
            println!("{:>10} -> {:>10} bytes  {:<8} {:>9.1} us", o, nw, if m { "moved" } else { "in place" }, ns as f64 / 1000.0);
        }
    }
    println!("reallocs {}  moved {}  final cap {}  total {:.1} ms", n, moved, v.capacity(), total.as_secs_f64() * 1e3);
}
```

---

## Run it

```sh
rustc -O --edition 2021 stdvec.rs -o stdvec 2>&1
./stdvec | tee out/stdvec.txt
```

```output
--- capacities while pushing 20 elements
Vec<u8>        size    1: capacity [0, 8, 16, 32]
Vec<u32>       size    4: capacity [0, 4, 8, 16, 32]
Vec<[u8;2048]> size 2048: capacity [0, 1, 2, 4, 8, 16, 32]
--- reserve, reserve_exact, with_capacity, shrink_to_fit, collect
len 4 cap 4: reserve(1) -> cap 8   reserve_exact(1) -> cap 5
with_capacity(1000) + 1000 pushes: 1 allocation(s), cap 1000
1000 pushes from empty: cap 1024
after shrink_to_fit:    cap 1000
(0..1000).collect():    cap 1000
--- every realloc while pushing 10 million u32
     65536 ->     131072 bytes  moved         85.5 us
    131072 ->     262144 bytes  moved         47.2 us
    262144 ->     524288 bytes  moved         14.9 us
    524288 ->    1048576 bytes  moved         19.9 us
   1048576 ->    2097152 bytes  moved         28.4 us
   2097152 ->    4194304 bytes  moved         36.9 us
   4194304 ->    8388608 bytes  in place       8.4 us
   8388608 ->   16777216 bytes  moved         36.8 us
  16777216 ->   33554432 bytes  moved         45.9 us
  33554432 ->   67108864 bytes  moved         77.8 us
reallocs 22  moved 10  final cap 16777216  total 75.9 ms
```

- first capacities: 8 for 1-byte elements, 4 up to 1 KiB, 1 for larger ones, then doubling
- `reserve(1)` still doubles (8); `reserve_exact(1)` gives exactly 5
- `with_capacity` + 1000 pushes: one allocation; `collect()` from a sized range allocates exactly 1000
- 32 → 64 MiB in about 78 µs: far too fast to have copied 32 MiB (timings from the video's VPS run)

---

## glibc grows big blocks with mremap

```sh
strace -e trace=mremap ./stdvec 2>&1 >/dev/null | tail -4 | tee out/strace.txt
```

```output
mremap(0x743240600000, 8392704, 16781312, MREMAP_MAYMOVE) = 0x74323f400000
mremap(0x74323f400000, 16781312, 33558528, MREMAP_MAYMOVE) = 0x74323d200000
mremap(0x74323d200000, 33558528, 67112960, MREMAP_MAYMOVE) = 0x743239000000
+++ exited with 0 +++
```

Large blocks are separate mappings: the kernel moves their pages to a new address by editing page tables, without copying bytes. Your addresses will differ.

---

## A reference cannot survive a push

```rust badref.rs
// dsa02: a reference into a Vec cannot survive a push (which may reallocate).
// This file does not compile, on purpose.
fn main() {
    let mut v = vec![1, 2, 3, 4];
    let first = &v[0];
    v.push(5);                       // may move the buffer
    println!("{}", first);           // would read freed memory
}
```

```sh
rustc --edition 2021 badref.rs -o badref 2>&1 | head -12 | tee out/badref.txt
```

```output
error[E0502]: cannot borrow `v` as mutable because it is also borrowed as immutable
 --> badref.rs:6:5
  |
5 |     let first = &v[0];
  |                  - immutable borrow occurs here
6 |     v.push(5);                       // may move the buffer
  |     ^^^^^^^^^ mutable borrow occurs here
7 |     println!("{}", first);           // would read freed memory
  |                    ----- immutable borrow later used here

error: aborting due to previous error
```

`push` may move the buffer, so it needs `&mut v` while `first` still borrows it. In C++ this compiles and dangles; in Rust it is error E0502. Keep an index, or copy the value out first.

---

## Cheat sheet

- a dynamic array is **pointer, length, capacity**; push writes slot `len`, and grows only when `len == cap`
- a grow allocates a bigger buffer, copies every element, frees the old one
- growing by a constant **factor** makes push amortized O(1); a constant **step** makes n pushes O(n²)
- Rust's `Vec` doubles, starting at 8, 4 or 1 depending on element size
- `with_capacity` / `reserve` when the size is known; `reserve_exact` only when no more pushes follow
- a long-lived `Vec` keeps its capacity until `shrink_to_fit` or drop
- `realloc` of large blocks becomes `mremap` in glibc: no byte copy
- growth moves the buffer: no references across a push (Rust rejects it at compile time)

Next: **dsa03**, linked lists.
