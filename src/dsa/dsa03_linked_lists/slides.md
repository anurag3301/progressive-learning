<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` (no Cargo, no crates). These outputs are from **rustc 1.75** on Ubuntu 24.04 with glibc malloc, on a small VPS (2 vCPU Xeon E5-2680 v4).

```sh
rustc --version
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

`list.rs` includes the shared tracer with `#[path = "../../_common/trace.rs"]`, so keep this layout:

```sh
mkdir -p course/_common course/dsa03/demo/out
cd course/dsa03/demo      # trace.rs goes in course/_common, the .rs files of the next slides here
```

---

## The shared tracer

Every traced step prints one `TRACE {json}` line, the video replays them. `NO_TRACE=1` silences it for timing runs. `list.rs` adds its own linked-list ops (`new`, `link`, `free`) in the same format.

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

## The list: list.rs

A singly linked list with `Option<Box<Node>>`: `push_front`, `pop_front`, `push_back` (walk with a cursor), `remove`, `reverse`, an iterator, and a `Drop` that loops instead of recursing. The modes `time`, `mem` and `deep` are the later slides.

```rust list.rs
// dsa03: a singly linked list with Option<Box<Node>>, traced step by step.
//   ./list trace   replay scenario (TRACE lines are what the video animates)
//   ./list time    timings against Vec, VecDeque and std's LinkedList (NO_TRACE=1)
//   ./list mem     resident memory for one million elements
//   ./list deep N  drop a list of N nodes on a thread with a 256 KiB stack
#[path = "../../_common/trace.rs"]
mod trace;
use trace::Tracer;

use std::collections::{LinkedList, VecDeque};
use std::hint::black_box;
use std::time::Instant;

type Link = Option<Box<Node>>;

struct Node {
    val: u32,
    next: Link,
}

pub struct List {
    head: Link,
    len: usize,
    tr: Tracer,
}

// Linked-list trace ops, same TRACE format as trace.rs: nodes are named by value.
// A macro, so the text is only formatted when tracing is on.
macro_rules! ev {
    ($tr:expr, $($fmt:tt)*) => {
        if $tr.on {
            println!("TRACE {{{}}}", format!($($fmt)*));
        }
    };
}
fn id(l: &Link) -> String {
    match l {
        Some(n) => n.val.to_string(),
        None => "null".to_string(),
    }
}

impl List {
    pub fn new(tr: Tracer) -> Self {
        List { head: None, len: 0, tr }
    }

    // O(1): the new node points at the old head, then becomes the head
    pub fn push_front(&mut self, val: u32) {
        let node = Box::new(Node { val, next: self.head.take() });
        ev!(self.tr, "\"op\":\"new\",\"i\":{}", val);
        ev!(self.tr, "\"op\":\"link\",\"i\":{},\"j\":{}", val, id(&node.next));
        self.head = Some(node);
        ev!(self.tr, "\"op\":\"ptr\",\"name\":\"head\",\"i\":{}", val);
        self.len += 1;
    }

    // O(1): unlink the head, hand back its value, free the node
    pub fn pop_front(&mut self) -> Option<u32> {
        self.head.take().map(|node| {
            self.head = node.next;
            ev!(self.tr, "\"op\":\"ptr\",\"name\":\"head\",\"i\":{}", id(&self.head));
            ev!(self.tr, "\"op\":\"free\",\"i\":{}", node.val);
            self.len -= 1;
            node.val
        })
    }

    // O(n): walk to the last link (a None), then put the new node there
    pub fn push_back(&mut self, val: u32) {
        let mut cur = &mut self.head;
        let mut last: Option<u32> = None;
        while let Some(node) = cur {
            self.tr.look(node.val as usize);
            last = Some(node.val);
            cur = &mut node.next;
        }
        *cur = Some(Box::new(Node { val, next: None }));
        ev!(self.tr, "\"op\":\"new\",\"i\":{}", val);
        match last {
            Some(l) => ev!(self.tr, "\"op\":\"link\",\"i\":{},\"j\":{}", l, val),
            None => ev!(self.tr, "\"op\":\"ptr\",\"name\":\"head\",\"i\":{}", val),
        }
        self.len += 1;
    }

    // O(n) to find, O(1) to unlink: the link that points at the node is
    // overwritten with the node's own next
    pub fn remove(&mut self, val: u32) -> bool {
        let mut cur = &mut self.head;
        let mut last: Option<u32> = None;
        while cur.as_ref().map_or(false, |n| n.val != val) {
            let node = cur.as_mut().unwrap();
            self.tr.look(node.val as usize);
            last = Some(node.val);
            cur = &mut node.next;
        }
        match cur.take() {
            None => false,
            Some(node) => {
                self.tr.look(node.val as usize);
                *cur = node.next;
                match last {
                    Some(l) => ev!(self.tr, "\"op\":\"link\",\"i\":{},\"j\":{}", l, id(cur)),
                    None => ev!(self.tr, "\"op\":\"ptr\",\"name\":\"head\",\"i\":{}", id(cur)),
                }
                ev!(self.tr, "\"op\":\"free\",\"i\":{}", node.val);
                self.len -= 1;
                true
            }
        }
    }

    // O(n), no allocation: turn every next pointer around
    pub fn reverse(&mut self) {
        let mut prev: Link = None;
        let mut cur = self.head.take();
        while let Some(mut node) = cur {
            cur = node.next.take();
            ev!(self.tr, "\"op\":\"ptr\",\"name\":\"cur\",\"i\":{}", node.val);
            node.next = prev;
            ev!(self.tr, "\"op\":\"link\",\"i\":{},\"j\":{}", node.val, id(&node.next));
            prev = Some(node);
            ev!(self.tr, "\"op\":\"ptr\",\"name\":\"prev\",\"i\":{}", id(&prev));
        }
        self.head = prev;
        ev!(self.tr, "\"op\":\"ptr\",\"name\":\"head\",\"i\":{}", id(&self.head));
    }

    pub fn peek(&self) -> Option<&u32> {
        self.head.as_ref().map(|n| &n.val)
    }

    pub fn iter(&self) -> Iter<'_> {
        Iter { next: self.head.as_deref() }
    }

    // used by the scattered benchmark: link an existing allocation
    fn push_front_node(&mut self, mut node: Box<Node>) {
        node.next = self.head.take();
        self.head = Some(node);
        self.len += 1;
    }
}

pub struct Iter<'a> {
    next: Option<&'a Node>,
}

impl<'a> Iterator for Iter<'a> {
    type Item = &'a u32;
    fn next(&mut self) -> Option<Self::Item> {
        self.next.map(|node| {
            self.next = node.next.as_deref();
            &node.val
        })
    }
}

// Without this, dropping head drops its Box, which drops the next Box, and so on:
// one stack frame per node. Here each node is detached before it is freed.
impl Drop for List {
    fn drop(&mut self) {
        let mut cur = self.head.take();
        while let Some(mut node) = cur {
            cur = node.next.take();
        }
    }
}

fn show(l: &List) {
    let v: Vec<u32> = l.iter().copied().collect();
    println!("list: {:?}  len {}", v, l.len);
}

fn trace_run() {
    let mut l = List::new(Tracer::new());
    Tracer::new().note("push_front 42, 17, 8, 5");
    for v in [42, 17, 8, 5] {
        l.push_front(v);
    }
    show(&l);
    Tracer::new().note("push_back 99: walk to the end");
    l.push_back(99);
    show(&l);
    Tracer::new().note("pop_front");
    let p = l.pop_front();
    println!("pop_front -> {:?}", p);
    show(&l);
    Tracer::new().note("reverse");
    l.reverse();
    show(&l);
    Tracer::new().note("remove 17");
    let r = l.remove(17);
    println!("remove(17) -> {}", r);
    show(&l);
    println!("peek -> {:?}", l.peek());
}

fn best<F: FnMut() -> u64>(mut f: F) -> (f64, u64) {
    let mut best = f64::MAX;
    let mut r = 0;
    for _ in 0..3 {
        let t = Instant::now();
        r = f();
        best = best.min(t.elapsed().as_secs_f64());
    }
    (best, r)
}

fn xorshift(s: &mut u64) -> u64 {
    *s ^= *s << 13;
    *s ^= *s >> 7;
    *s ^= *s << 17;
    *s
}

fn time_run() {
    let n: usize = 1_000_000;
    println!("n = {}, best of 3, ns per element (push+drop: build it, then free it)", n);
    let ns = |s: f64| s * 1e9 / n as f64;

    let (t, _) = best(|| {
        let mut v = Vec::new();
        for i in 0..n as u32 { v.push(i); }
        black_box(&v);
        v.len() as u64
    });
    println!("push+drop  Vec::push              {:6.1}", ns(t));
    let (t, _) = best(|| {
        let mut l = List::new(Tracer::off());
        for i in 0..n as u32 { l.push_front(i); }
        black_box(&l);
        l.len as u64
    });
    println!("push+drop  List::push_front       {:6.1}", ns(t));
    let (t, _) = best(|| {
        let mut d = VecDeque::new();
        for i in 0..n as u32 { d.push_front(i); }
        black_box(&d);
        d.len() as u64
    });
    println!("push+drop  VecDeque::push_front   {:6.1}", ns(t));
    let (t, _) = best(|| {
        let mut l = LinkedList::new();
        for i in 0..n as u32 { l.push_back(i); }
        black_box(&l);
        l.len() as u64
    });
    println!("push+drop  std LinkedList         {:6.1}", ns(t));

    let v: Vec<u32> = (0..n as u32).collect();
    let mut l = List::new(Tracer::off());
    for i in (0..n as u32).rev() { l.push_front(i); }
    let sl: LinkedList<u32> = (0..n as u32).collect();
    // the same values, but the nodes are linked in a shuffled memory order
    let mut boxes: Vec<Box<Node>> = (0..n as u32).map(|i| Box::new(Node { val: i, next: None })).collect();
    let mut s = 0x9E3779B97F4A7C15u64;
    for i in (1..n).rev() {
        let j = (xorshift(&mut s) % (i as u64 + 1)) as usize;
        boxes.swap(i, j);
    }
    let mut sc = List::new(Tracer::off());
    for b in boxes { sc.push_front_node(b); }

    let (t, a) = best(|| black_box(sum_vec(black_box(&v))));
    println!("sum        Vec                    {:6.2}   (sum {})", ns(t), a);
    let (t, b) = best(|| black_box(sum_list(black_box(&l))));
    println!("sum        List, nodes in order   {:6.2}   (sum {})", ns(t), b);
    let (t, c) = best(|| black_box(sum_std(black_box(&sl))));
    println!("sum        std LinkedList         {:6.2}   (sum {})", ns(t), c);
    let (t, d) = best(|| black_box(sum_list(black_box(&sc))));
    println!("sum        List, nodes shuffled   {:6.2}   (sum {})", ns(t), d);
}

#[inline(never)]
fn sum_vec(v: &Vec<u32>) -> u64 {
    v.iter().map(|&x| x as u64).sum()
}
#[inline(never)]
fn sum_list(l: &List) -> u64 {
    l.iter().map(|&x| x as u64).sum()
}
#[inline(never)]
fn sum_std(l: &LinkedList<u32>) -> u64 {
    l.iter().map(|&x| x as u64).sum()
}

fn rss_kb() -> u64 {
    let s = std::fs::read_to_string("/proc/self/statm").unwrap();
    let pages: u64 = s.split_whitespace().nth(1).unwrap().parse().unwrap();
    pages * 4
}

fn mem_run() {
    let n = 1_000_000u32;
    println!("size_of::<Node>() = {} bytes", std::mem::size_of::<Node>());
    let r0 = rss_kb();
    let v: Vec<u32> = (0..n).collect();
    let r1 = rss_kb();
    println!("Vec<u32>, 1M elements:  +{} KiB", r1 - r0);
    let mut l = List::new(Tracer::off());
    for i in 0..n { l.push_front(i); }
    let r2 = rss_kb();
    println!("List,     1M elements:  +{} KiB  ({:.1} bytes per element)",
             r2 - r1, (r2 - r1) as f64 * 1024.0 / n as f64);
    black_box((&v, &l));
}

fn deep_run(n: u32) {
    let h = std::thread::Builder::new().stack_size(256 * 1024).spawn(move || {
        let mut l = List::new(Tracer::off());
        for i in 0..n { l.push_front(i); }
        println!("built {} nodes, dropping", l.len);
        drop(l);
        println!("dropped");
    }).unwrap();
    h.join().unwrap();
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    match args.get(1).map(|s| s.as_str()) {
        Some("time") => time_run(),
        Some("mem") => mem_run(),
        Some("deep") => deep_run(args[2].parse().unwrap()),
        _ => trace_run(),
    }
}
```

---

## Run the traced scenario

```sh
rustc -O --edition 2021 list.rs -o list
./list trace > out/trace.txt; grep -v TRACE out/trace.txt
```

```output
list: [5, 8, 17, 42]  len 4
list: [5, 8, 17, 42, 99]  len 5
pop_front -> Some(5)
list: [8, 17, 42, 99]  len 4
list: [99, 42, 17, 8]  len 4
remove(17) -> true
list: [99, 42, 8]  len 3
peek -> Some(99)
```

- `push_front` puts the newest value first: 5 was pushed last
- `push_back(99)` walked all four nodes before linking 99 after 42
- `reverse` allocated nothing: the same four nodes, every `next` turned around
- `out/trace.txt` holds the `TRACE` lines the video animates; open it to follow every pointer change

---

## Memory: one allocation per element

```sh
./list mem | tee out/mem.txt
```

```output
size_of::<Node>() = 16 bytes
Vec<u32>, 1M elements:  +3968 KiB
List,     1M elements:  +31232 KiB  (32.0 bytes per element)
```

- a node is 16 bytes (4 value, 4 padding, 8 pointer), but each one is its own `malloc`
- glibc's smallest chunk on 64-bit is 32 bytes: 8 times the memory of the `Vec` here
- resident memory is read from `/proc/self/statm`, so your numbers can differ slightly

---

## Time: Vec vs linked lists

```sh
NO_TRACE=1 ./list time | tee out/time.txt
```

```output
n = 1000000, best of 3, ns per element (push+drop: build it, then free it)
push+drop  Vec::push                 8.0
push+drop  List::push_front        171.0
push+drop  VecDeque::push_front      7.9
push+drop  std LinkedList          147.2
sum        Vec                      1.28   (sum 499999500000)
sum        List, nodes in order    57.74   (sum 499999500000)
sum        std LinkedList          55.56   (sum 499999500000)
sum        List, nodes shuffled   168.35   (sum 499999500000)
```

- measured on a small VPS; the numbers moved a lot between runs (the `Vec` sum was 0.78 to 6.6 ns), the ranking did not
- every list element costs a `malloc` and a `free`; `Vec` and `VecDeque` allocate a handful of times
- the shuffled list is the realistic case: same nodes, linked out of memory order, so most steps miss the cache

---

## The trap: the generated drop recurses

Without a `Drop` impl, dropping the head `Box` drops the next one inside it: one stack frame per node. The demo uses a 256 KiB thread stack to reach the limit quickly.

```rust naive_drop.rs
// dsa03: the same list WITHOUT a hand-written Drop. Dropping the head Box drops
// the next Box inside it, recursively: one stack frame per node.
//   ./naive_drop N   build N nodes on a thread with a 256 KiB stack, then drop them
type Link = Option<Box<Node>>;

struct Node {
    val: u32,
    next: Link,
}

fn main() {
    let n: u32 = std::env::args().nth(1).unwrap().parse().unwrap();
    let h = std::thread::Builder::new().stack_size(256 * 1024).spawn(move || {
        let mut head: Link = None;
        for i in 0..n {
            head = Some(Box::new(Node { val: i, next: head }));
        }
        println!("built {} nodes, first value {}, dropping", n, head.as_ref().unwrap().val);
        drop(head);
        println!("dropped");
    }).unwrap();
    h.join().unwrap();
}
```

```sh
rustc -O --edition 2021 naive_drop.rs -o naive_drop
./naive_drop 1000 | tee out/naive_1000.txt
./naive_drop 100000 2>&1 | tee out/naive_100000.txt
```

```output
built 1000 nodes, first value 999, dropping
dropped
built 100000 nodes, first value 99999, dropping
thread '<unknown>' has overflowed its stack
fatal runtime error: stack overflow
Aborted (core dumped)
```

(trimmed: the compiler's dead-code warning about `next` is left out.)

---

## The fix: drop in a loop

`List`'s `Drop` (in `list.rs`) takes each node's `next` before the node is dropped, so nothing recurses. std's `LinkedList` (Rust 1.75) does the same with `pop_front_node` in a `while` loop.

```sh
./list deep 100000 | tee out/deep.txt
```

```output
built 100000 nodes, dropping
dropped
```

---

## Why Rust makes it hard: two owners

A doubly linked node is pointed at by both neighbours. `Box` has one owner, so this does not compile.

```rust doubly.rs
// dsa03: a doubly linked node in safe Rust. Each node is pointed at by two
// neighbours, so plain Box (one owner) cannot express it. This does not compile.
struct Node {
    val: u32,
    next: Option<Box<Node>>,
    prev: Option<Box<Node>>,
}

fn main() {
    let mut a = Box::new(Node { val: 1, next: None, prev: None });
    let b = Box::new(Node { val: 2, next: None, prev: Some(a) });
    a.next = Some(b);
    println!("{}", a.val);
}
```

```sh
rustc --edition 2021 doubly.rs -o doubly 2>&1 | head -14 | tee out/doubly.txt
```

```output
error[E0382]: borrow of moved value: `*a`
  --> doubly.rs:13:20
   |
10 |     let mut a = Box::new(Node { val: 1, next: None, prev: None });
   |         ----- move occurs because `a` has type `Box<Node>`, which does not implement the `Copy` trait
11 |     let b = Box::new(Node { val: 2, next: None, prev: Some(a) });
   |                                                            - value moved here
12 |     a.next = Some(b);
13 |     println!("{}", a.val);
   |                    ^^^^^ value borrowed here after move
```

- the ways out: `Rc<RefCell<Node>>` with `Weak` back links, raw pointers behind a safe API (std uses `Option<NonNull<Node<T>>>`), or an arena of nodes linked by indices

---

## Cheat sheet

- a linked list is separately allocated nodes: push/pop at the front **O(1)**, index or find **O(n)**
- in Rust: `type Link = Option<Box<Node>>`; `Option::take()` moves a node out and leaves `None`
- walk with a cursor `&mut Link` (points at a link, not a node): no special case for the empty list
- `reverse` needs no allocation: `cur = node.next.take(); node.next = prev; prev = Some(node)`
- always write a looping `Drop` for long lists; the generated one recurses and can overflow the stack
- doubly linked lists need shared ownership, `unsafe` raw pointers, or indices
- cost here: 32 bytes per `u32` element; walking a scattered list was over 100x slower than a `Vec`
- the std docs: it is almost always better to use `Vec` or `VecDeque`

Next: **dsa04**, stacks, queues and ring buffers.
