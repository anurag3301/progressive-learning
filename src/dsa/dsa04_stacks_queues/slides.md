<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` (no Cargo, no crates). These outputs are from **rustc 1.75** on Ubuntu 24.04, on a small VPS (2 vCPU Xeon E5-2680 v4).

```sh
rustc --version
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

`ring.rs` includes the shared tracer with `#[path = "../../_common/trace.rs"]`, so keep this layout:

```sh
mkdir -p course/_common course/dsa04/demo/out
cd course/dsa04/demo      # trace.rs goes in course/_common, ring.rs here
```

---

## The shared tracer

Every traced step prints one `TRACE {json}` line; the video replays them. `NO_TRACE=1` silences it for the timing run.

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

## The whole demo: ring.rs

One file, six modes: `stack`, `naive`, `ring`, `deque`, `counters`, `time`. The ring's trace calls sit behind `if self.tr.on`, because `Tracer` builds its string before checking.

```rust ring.rs
// dsa04: a stack, a naive queue and a ring buffer, written from scratch and traced.
// Modes: stack | naive | ring | deque | counters | time
//   rustc -O --edition 2021 ring.rs -o ring && ./ring ring
#[path = "../../_common/trace.rs"]
mod trace;
use std::collections::VecDeque;
use std::hint::black_box;
use std::time::Instant;
use trace::Tracer;

// ---------------------------------------------------------------- a stack on a Vec
fn check_brackets(s: &str, tr: &Tracer) -> bool {
    let mut stack: Vec<char> = Vec::new();
    for c in s.chars() {
        tr.note(&format!("read {}", c));
        match c {
            '(' | '[' | '{' => {
                tr.set(stack.len(), format!("\"{}\"", c)); // push: write slot len
                tr.mark(stack.len(), "base");
                stack.push(c);
                tr.ptr("top", stack.len());
            }
            ')' | ']' | '}' => {
                let want = match c { ')' => '(', ']' => '[', _ => '{' };
                if !stack.is_empty() {
                    tr.look(stack.len() - 1); // peek at the top
                }
                match stack.pop() {
                    Some(open) if open == want => {
                        tr.mark(stack.len(), "dim"); // popped: outside len now
                        tr.ptr("top", stack.len());
                    }
                    _ => {
                        tr.note(&format!("{} does not match: unbalanced", c));
                        return false;
                    }
                }
            }
            _ => {}
        }
    }
    tr.note(if stack.is_empty() { "end: stack empty, balanced" } else { "end: stack not empty" });
    stack.is_empty()
}

// ---------------------------------------------------------------- a queue on a Vec
fn naive_queue(tr: &Tracer) {
    let mut q: Vec<u32> = Vec::new();
    for v in [10, 20, 30, 40, 50, 60] {
        tr.set(q.len(), v);
        q.push(v);
    }
    let mut moved = 0;
    for _ in 0..2 {
        tr.note("pop front: remove(0)");
        tr.look(0);
        let v = q.remove(0); // every later element shifts left by one
        for i in 0..q.len() {
            tr.set(i, q[i]);
            moved += 1;
        }
        tr.mark(q.len(), "dim");
        println!("popped {}, queue now {:?}", v, q);
    }
    println!("2 pops moved {} elements", moved);
}

// ---------------------------------------------------------------- the ring buffer
struct Ring<T> {
    buf: Vec<Option<T>>, // capacity slots; None = never written or popped
    head: usize,         // slot of the first element
    len: usize,          // number of elements
    tr: Tracer,
}

impl<T: Copy + std::fmt::Display> Ring<T> {
    fn with_capacity(cap: usize, tr: Tracer) -> Self {
        Ring { buf: vec![None; cap], head: 0, len: 0, tr }
    }
    fn cap(&self) -> usize {
        self.buf.len()
    }
    fn tail(&self) -> usize {
        (self.head + self.len) % self.cap() // the next free slot
    }
    fn push_back(&mut self, v: T) {
        if self.len == self.cap() {
            self.grow();
        }
        let t = self.tail();
        self.buf[t] = Some(v);
        self.len += 1;
        if self.tr.on {
            self.tr.set(t, v);
            self.tr.mark(t, "base");
            self.tr.ptr("tail", self.tail());
        }
    }
    fn pop_front(&mut self) -> Option<T> {
        if self.len == 0 {
            return None;
        }
        let h = self.head;
        let v = self.buf[h].take();
        self.head = (h + 1) % self.cap();
        self.len -= 1;
        if self.tr.on {
            self.tr.look(h);
            self.tr.mark(h, "dim");
            self.tr.ptr("head", self.head);
        }
        v
    }
    fn grow(&mut self) {
        let old = self.cap();
        let new_cap = old * 2;
        self.tr.note(&format!("full: grow {} -> {}", old, new_cap));
        let mut nb: Vec<Option<T>> = vec![None; new_cap];
        for i in 0..self.len {
            let from = (self.head + i) % old; // logical order, unwrapped
            nb[i] = self.buf[from].take();
            if self.tr.on {
                self.tr.look(from);
                self.tr.set(i, nb[i].unwrap());
            }
        }
        self.buf = nb;
        self.head = 0;
        self.tr.note("grown: head 0, elements unwrapped");
    }
    fn show(&self) -> String {
        let slots: Vec<String> = self.buf.iter()
            .map(|s| s.map_or("·".to_string(), |v| v.to_string())).collect();
        format!("[{}]  head={} tail={} len={} cap={}",
                slots.join(" "), self.head, self.tail(), self.len, self.cap())
    }
}

fn ring_demo() {
    let mut r: Ring<u32> = Ring::with_capacity(8, Tracer::new());
    r.tr.ptr("head", 0);
    r.tr.ptr("tail", 0);
    r.tr.note("push 10 .. 60");
    for v in [10, 20, 30, 40, 50, 60] { r.push_back(v); }
    println!("{}", r.show());
    r.tr.note("pop 4");
    for _ in 0..4 { r.pop_front(); }
    println!("{}", r.show());
    r.tr.note("push 70 .. 110: tail wraps");
    for v in [70, 80, 90, 100, 110] { r.push_back(v); }
    println!("{}", r.show());
    r.tr.note("push 120 .. 130");
    for v in [120, 130] { r.push_back(v); }
    println!("{}", r.show());
}

// ---------------------------------------------------------------- the real VecDeque
fn deque_demo() {
    let mut d: VecDeque<u32> = VecDeque::with_capacity(8);
    println!("size_of VecDeque<u32> = {} bytes", std::mem::size_of::<VecDeque<u32>>());
    println!("with_capacity(8): capacity {}", d.capacity());
    for v in [10, 20, 30, 40, 50, 60] { d.push_back(v); }
    for _ in 0..4 { d.pop_front(); }
    for v in [70, 80, 90, 100, 110] { d.push_back(v); }
    println!("{:?}  as_slices {:?}", d, d.as_slices());
    d.push_back(120);
    println!("len {} capacity {}  as_slices {:?}", d.len(), d.capacity(), d.as_slices());
    d.push_back(130);
    println!("len {} capacity {}  as_slices {:?}", d.len(), d.capacity(), d.as_slices());
    d.push_front(5);
    println!("push_front(5): as_slices {:?}", d.as_slices());
    d.make_contiguous();
    println!("make_contiguous: as_slices {:?}", d.as_slices());
}

// ---------------------------------------------------------------- kfifo-style counters
fn counters_demo() {
    // in and out only ever grow (wrapping); size is a power of two
    let size: u32 = 8;
    let mask = size - 1;
    let mut inn: u32 = u32::MAX - 2; // close to overflow on purpose
    let out: u32 = u32::MAX - 4;
    for _ in 0..4 {
        let len = inn.wrapping_sub(out);
        println!("in={:>10} out={:>10}  len=in-out={}  in&mask={}  full={}",
                 inn, out, len, inn & mask, len > mask);
        inn = inn.wrapping_add(1);
    }
}

// ---------------------------------------------------------------- timing
fn best<F: FnMut() -> u64>(mut f: F) -> f64 {
    let mut b = f64::MAX;
    for _ in 0..3 {
        let t = Instant::now();
        black_box(f());
        b = b.min(t.elapsed().as_secs_f64());
    }
    b
}

fn time_queues() {
    println!("FIFO, steady state: queue holds `size` items, then `ops` push+pop pairs");
    println!("{:>8} {:>14} {:>14} {:>14}", "size", "Vec remove(0)", "VecDeque", "Ring");
    for &size in &[16usize, 1_000, 100_000] {
        let ops = 1_000_000usize;
        let vec_ops = if size >= 100_000 { 10_000 } else { 200_000 };
        let tv = best(|| {
            let mut q: Vec<u64> = (0..size as u64).collect();
            let mut s = 0;
            for i in 0..vec_ops { q.push(i as u64); s += q.remove(0); }
            s
        }) / vec_ops as f64;
        let td = best(|| {
            let mut q: VecDeque<u64> = (0..size as u64).collect();
            let mut s = 0;
            for i in 0..ops { q.push_back(i as u64); s += q.pop_front().unwrap(); }
            s
        }) / ops as f64;
        let tr = best(|| {
            let mut q: Ring<u64> = Ring::with_capacity(size + 1, Tracer::off());
            for i in 0..size as u64 { q.push_back(i); }
            let mut s = 0;
            for i in 0..ops { q.push_back(i as u64); s += q.pop_front().unwrap(); }
            s
        }) / ops as f64;
        println!("{:>8} {:>11.1} ns {:>11.1} ns {:>11.1} ns", size, tv * 1e9, td * 1e9, tr * 1e9);
    }
    let n = 1_000_000u64;
    let ts = best(|| {
        let mut st: Vec<u64> = Vec::new();
        for i in 0..n { st.push(i); }
        let mut s = 0;
        while let Some(v) = st.pop() { s += v; }
        s
    }) / n as f64;
    println!("stack: Vec push + pop, 1000000 items: {:.1} ns per item", ts * 1e9);
}

fn main() {
    let mode = std::env::args().nth(1).unwrap_or_default();
    let tr = Tracer::new();
    match mode.as_str() {
        "stack" => {
            println!("{{[()()]}} balanced: {}", check_brackets("{[()()]}", &tr));
            println!("([)] balanced: {}", check_brackets("([)]", &Tracer::off()));
        }
        "naive" => naive_queue(&tr),
        "ring" => ring_demo(),
        "deque" => deque_demo(),
        "counters" => counters_demo(),
        "time" => time_queues(),
        _ => eprintln!("usage: ring stack|naive|ring|deque|counters|time"),
    }
}
```

---

## Build it

```sh
rustc -O --edition 2021 ring.rs -o ring
```

- no output means no warnings
- `-O` matters for the timing slide; the traces are the same without it

---

## A stack: balanced brackets

```sh
./ring stack > out/stack.txt; grep -v TRACE out/stack.txt
```

```output
{[()()]} balanced: true
([)] balanced: false
```

- push is `Vec::push`, pop is `Vec::pop` (an `Option`, so an empty stack is `None`, not a crash)
- `{[()()]}`: three pushes, four matching pops, stack empty at the end
- `([)]`: `)` pops `[`, a mismatch, so `false`
- `out/stack.txt` holds the `TRACE` lines the video replays

---

## A queue on a Vec: remove(0)

```sh
./ring naive > out/naive.txt; grep -v TRACE out/naive.txt
```

```output
popped 10, queue now [20, 30, 40, 50, 60]
popped 20, queue now [30, 40, 50, 60]
2 pops moved 9 elements
```

- `remove(0)` shifts every remaining element one slot left
- the first pop moved 5 elements, the second 4: pop front is **O(n)**

---

## The ring buffer

```sh
./ring ring > out/ring.txt; grep -v TRACE out/ring.txt
```

```output
[10 20 30 40 50 60 · ·]  head=0 tail=6 len=6 cap=8
[· · · · 50 60 · ·]  head=4 tail=6 len=2 cap=8
[90 100 110 · 50 60 70 80]  head=4 tail=3 len=7 cap=8
[50 60 70 80 90 100 110 120 130 · · · · · · ·]  head=0 tail=9 len=9 cap=16
```

- line 1: six pushes, `tail = (head + len) % cap` moved to 6
- line 2: four pops moved `head` to 4; nothing was shifted
- line 3: 90, 100, 110 wrapped around into slots 0..2
- line 4: after 120 the ring was full (`len == cap`); pushing 130 grew it to 16 and copied the elements in logical order, so `head` is 0 again

---

## The real VecDeque

```sh
./ring deque | tee out/deque.txt
```

```output
size_of VecDeque<u32> = 32 bytes
with_capacity(8): capacity 8
[50, 60, 70, 80, 90, 100, 110]  as_slices ([50, 60, 70, 80], [90, 100, 110])
len 8 capacity 8  as_slices ([50, 60, 70, 80], [90, 100, 110, 120])
len 9 capacity 16  as_slices ([50, 60, 70, 80], [90, 100, 110, 120, 130])
push_front(5): as_slices ([5, 50, 60, 70, 80], [90, 100, 110, 120, 130])
make_contiguous: as_slices ([5, 50, 60, 70, 80, 90, 100, 110, 120, 130], [])
```

- `head`, `len` and a `RawVec` (pointer + capacity): four 8-byte words, 32 bytes
- `as_slices` shows the wrap: two slices once the elements wrap past the end
- growing to 16 did **not** unwrap it: std's `grow` doubles the buffer, then `handle_capacity_increase` moves only the shorter part
- `make_contiguous` rotates the elements in place into one slice

---

## kfifo-style counters

```sh
./ring counters | tee out/counters.txt
```

```output
in=4294967293 out=4294967291  len=in-out=2  in&mask=5  full=false
in=4294967294 out=4294967291  len=in-out=3  in&mask=6  full=false
in=4294967295 out=4294967291  len=in-out=4  in&mask=7  full=false
in=         0 out=4294967291  len=in-out=5  in&mask=0  full=false
```

- `in` and `out` only grow; the slot is `counter & mask` (size 8, mask 7)
- `in` overflowed to 0, yet `in - out` (wrapping) is still the right length, 5
- this needs a power-of-two size, which is why `__kfifo_alloc` calls `roundup_pow_of_two` (Linux v6.8, lib/kfifo.c)

---

## Timing

```sh
NO_TRACE=1 ./ring time | tee out/time.txt
```

```output
FIFO, steady state: queue holds `size` items, then `ops` push+pop pairs
    size  Vec remove(0)       VecDeque           Ring
      16        10.0 ns         4.7 ns        11.5 ns
    1000       210.5 ns         5.9 ns        14.5 ns
  100000     43850.8 ns         4.8 ns        12.6 ns
stack: Vec push + pop, 1000000 items: 8.1 ns per item
```

- measured on a small VPS (2 vCPU Xeon E5-2680 v4), best of 3; your numbers will differ, the shapes should not
- `Vec::remove(0)` grows with the queue size: about 44 microseconds per step at 100000 items
- `VecDeque` and our ring stay flat; ours is slower (an `Option` per slot and `%`, a division)

---

## Cheat sheet

- stack = LIFO: `Vec::push`, `Vec::pop`, `Vec::last` are all O(1)
- queue = FIFO: never `Vec::remove(0)` (O(n) per pop); use `VecDeque`
- a ring buffer keeps `head` + `len`; `tail = (head + len) % cap`; indices wrap
- with only head and tail, full and empty look the same: keep a length, waste a slot, or use free-running counters
- free-running counters need a power-of-two size: `slot = counter & mask`, `len = in - out` (wrapping)
- `VecDeque` (rustc 1.75): fields `head`, `len`, `buf`; `as_slices` returns two slices; `make_contiguous` gives one
- Linux pipes name it the other way: `head` is where the writer produces, `tail` where the reader consumes

Next: **dsa05**, hash tables.
