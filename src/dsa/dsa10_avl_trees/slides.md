<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c   source file (the word after the language is its path relative to demo/)
  ```sh         commands to type
  ```output     what they printed (real, from demo/out.txt)
-->

---

## What you need

Only **rustc**: no crates. Measured on a small VPS (2 vCPU Xeon E5-2680 v4, Ubuntu 24.04).

```sh
rustc --version
rustc -O --edition 2021 avl.rs -o avl
```

```output
$ rustc --version
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)

$ rustc -O --edition 2021 avl.rs -o avl
```

- Save `trace.rs` (next slide) as `../../_common/trace.rs`, or change the `#[path]` line in `avl.rs`.
- Run `mkdir -p out` once: the traces go there. Set `NO_TRACE=1` to silence them.

---

## trace.rs: the shared helper

Lives in `src/dsa/_common/trace.rs`. This program only uses its on/off switch and prints its own ops.

```rust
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

## avl.rs: the whole program

The tree, a checker, and one mode per experiment.

```rust avl.rs
// dsa10: an AVL tree, std only. Prints one TRACE line per comparison, link, balance
// check and rotation (keys are unique, so a key names its node).
use std::cmp::Ordering::{Equal, Greater, Less};
use std::collections::BTreeSet;
use std::hint::black_box;
use std::time::Instant;

#[path = "../../_common/trace.rs"]
mod trace;
use trace::Tracer;

type Link = Option<Box<Node>>;

struct Node {
    key: u32,
    height: i32, // of this subtree, a leaf has 1
    left: Link,
    right: Link,
}

fn height(link: &Link) -> i32 {
    link.as_ref().map_or(0, |n| n.height)
}

impl Node {
    fn update(&mut self) {
        self.height = 1 + height(&self.left).max(height(&self.right));
    }
    /// right minus left: must stay in -1..=1
    fn balance(&self) -> i32 {
        height(&self.right) - height(&self.left)
    }
}

#[derive(PartialEq)]
enum Mode {
    Avl,
    Plain,  // never rotate: the tree of dsa09
    Single, // forget the double rotation (a bug)
}

/// Counters and the trace.
struct Cx {
    mode: Mode,
    cmps: u64,
    rotations: u64,
    tr: Tracer,
}

fn show(k: Option<u32>) -> String {
    k.map_or("null".to_string(), |k| k.to_string())
}

impl Cx {
    fn new(mode: Mode, tr: Tracer) -> Self {
        Cx { mode, cmps: 0, rotations: 0, tr }
    }
    fn cmp(&mut self, key: u32, at: u32) {
        self.cmps += 1;
        if self.tr.on { println!("TRACE {{\"op\":\"cmp\",\"key\":{key},\"at\":{at}}}"); }
    }
    fn link(&self, parent: Option<u32>, child: u32) {
        if self.tr.on { println!("TRACE {{\"op\":\"link\",\"parent\":{},\"child\":{child}}}", show(parent)); }
    }
    fn free(&self, node: u32) {
        if self.tr.on { println!("TRACE {{\"op\":\"free\",\"node\":{node}}}"); }
    }
    fn bal(&self, n: &Node) {
        if self.tr.on { println!("TRACE {{\"op\":\"bal\",\"node\":{},\"bf\":{}}}", n.key, n.balance()); }
    }
    fn rot(&mut self, dir: &str, up: Option<u32>, down: u32, top: u32, moved: &Link) {
        self.rotations += 1;
        if self.tr.on {
            println!("TRACE {{\"op\":\"rot\",\"dir\":\"{dir}\",\"parent\":{},\"down\":{down},\"top\":{top},\"moved\":{}}}",
                show(up), show(moved.as_ref().map(|m| m.key)));
        }
    }
}

// ------------------------------------------------------------ rotations
/// The left child comes up, the old top goes down to the right.
fn rotate_right(link: &mut Link, up: Option<u32>, cx: &mut Cx) {
    let mut old = link.take().unwrap();
    let mut top = old.left.take().unwrap();
    cx.rot("right", up, old.key, top.key, &top.right);
    old.left = top.right.take(); // the middle subtree changes sides
    old.update(); // old first: it is below top now
    cx.bal(&old);
    top.right = Some(old);
    top.update();
    cx.bal(&top);
    *link = Some(top);
}

/// The mirror image.
fn rotate_left(link: &mut Link, up: Option<u32>, cx: &mut Cx) {
    let mut old = link.take().unwrap();
    let mut top = old.right.take().unwrap();
    cx.rot("left", up, old.key, top.key, &top.left);
    old.right = top.left.take();
    old.update();
    cx.bal(&old);
    top.left = Some(old);
    top.update();
    cx.bal(&top);
    *link = Some(top);
}

/// Update the height and rotate if needed. True if the height of this subtree changed.
fn fix(link: &mut Link, up: Option<u32>, cx: &mut Cx) -> bool {
    let node = link.as_mut().unwrap();
    let before = node.height;
    node.update();
    cx.bal(node);
    let (bf, at) = (node.balance(), Some(node.key));
    if bf == 2 && cx.mode != Mode::Plain {
        if node.right.as_ref().unwrap().balance() < 0 && cx.mode == Mode::Avl {
            rotate_right(&mut node.right, at, cx); // right-left
        }
        rotate_left(link, up, cx);
    } else if bf == -2 && cx.mode != Mode::Plain {
        if node.left.as_ref().unwrap().balance() > 0 && cx.mode == Mode::Avl {
            rotate_left(&mut node.left, at, cx); // left-right
        }
        rotate_right(link, up, cx);
    }
    height(link) != before
}

// ------------------------------------------------------------ insert, remove, contains
/// True if the subtree got higher, so the caller has to check its own balance.
fn insert(link: &mut Link, key: u32, up: Option<u32>, cx: &mut Cx) -> bool {
    let Some(node) = link else {
        *link = Some(Box::new(Node { key, height: 1, left: None, right: None }));
        cx.link(up, key);
        return true;
    };
    cx.cmp(key, node.key);
    let at = Some(node.key);
    let changed = match key.cmp(&node.key) {
        Less => insert(&mut node.left, key, at, cx),
        Greater => insert(&mut node.right, key, at, cx),
        Equal => return false,
    };
    changed && fix(link, up, cx)
}

/// True if the subtree got lower.
fn remove(link: &mut Link, key: u32, up: Option<u32>, cx: &mut Cx) -> bool {
    let Some(node) = link else { return false };
    cx.cmp(key, node.key);
    let at = Some(node.key);
    let changed = match key.cmp(&node.key) {
        Less => remove(&mut node.left, key, at, cx),
        Greater => remove(&mut node.right, key, at, cx),
        Equal => {
            let mut old = link.take().unwrap();
            match (old.left.take(), old.right.take()) {
                (None, None) => {
                    cx.free(key);
                    return true;
                }
                (Some(c), None) | (None, Some(c)) => {
                    cx.link(up, c.key);
                    cx.free(key);
                    *link = Some(c);
                    return true;
                }
                (left, mut right) => {
                    // the successor takes the place, as in dsa09
                    let (mut next, changed) = take_min(&mut right, at, cx);
                    cx.link(up, next.key);
                    next.left = left;
                    next.right = right;
                    next.height = old.height;
                    for child in [&next.left, &next.right].into_iter().flatten() {
                        cx.link(Some(next.key), child.key);
                    }
                    cx.free(key);
                    *link = Some(next);
                    changed
                }
            }
        }
    };
    changed && fix(link, up, cx)
}

/// Detach the smallest node, and rebalance on the way back.
fn take_min(link: &mut Link, up: Option<u32>, cx: &mut Cx) -> (Box<Node>, bool) {
    let node = link.as_mut().unwrap();
    if node.left.is_none() {
        let mut min = link.take().unwrap();
        *link = min.right.take();
        return (min, true);
    }
    let at = Some(node.key);
    let (min, changed) = take_min(&mut node.left, at, cx);
    (min, changed && fix(link, up, cx))
}

/// The same loop as in dsa09: balancing changes nothing here.
fn contains(mut link: &Link, key: u32) -> bool {
    while let Some(n) = link {
        link = match key.cmp(&n.key) {
            Less => &n.left,
            Greater => &n.right,
            Equal => return true,
        };
    }
    false
}

// ------------------------------------------------------------ checks and helpers
/// Checks order, stored heights and balance of every node; returns the height.
fn check(link: &Link, lo: Option<u32>, hi: Option<u32>) -> i32 {
    let Some(n) = link else { return 0 };
    assert!(lo.map_or(true, |lo| n.key > lo) && hi.map_or(true, |hi| n.key < hi));
    let (l, r) = (check(&n.left, lo, Some(n.key)), check(&n.right, Some(n.key), hi));
    assert!((l - r).abs() <= 1 && n.height == 1 + l.max(r));
    n.height
}

fn depth_sum(link: &Link, d: u64) -> u64 {
    link.as_ref().map_or(0, |n| d + depth_sum(&n.left, d + 1) + depth_sum(&n.right, d + 1))
}

/// The thinnest AVL tree of height h: subtrees of height h-1 and h-2.
fn thinnest(h: i32, next: &mut u32) -> Link {
    if h <= 0 { return None; }
    let left = thinnest(h - 1, next);
    *next += 1;
    let key = *next;
    let right = thinnest(h - 2, next);
    Some(Box::new(Node { key, height: h, left, right }))
}

fn trace_tree(link: &Link, up: Option<u32>, cx: &Cx) {
    if let Some(n) = link {
        cx.link(up, n.key);
        cx.bal(n);
        trace_tree(&n.left, Some(n.key), cx);
        trace_tree(&n.right, Some(n.key), cx);
    }
}

fn shuffled(n: u32) -> Vec<u32> {
    let mut v: Vec<u32> = (0..n).collect();
    let mut s = 0x9E37_79B9_7F4A_7C15u64;
    for i in (1..v.len()).rev() {
        s ^= s << 13; s ^= s >> 7; s ^= s << 17;
        v.swap(i, (s % (i as u64 + 1)) as usize);
    }
    v
}

fn build(keys: &[u32], mode: Mode, tr: Tracer) -> (Link, Cx) {
    let (mut root, mut cx) = (None, Cx::new(mode, tr));
    for &k in keys { insert(&mut root, k, None, &mut cx); }
    (root, cx)
}

fn main() {
    let arg = std::env::args().nth(1).unwrap_or_default();
    let small: Option<(Vec<u32>, Mode)> = match arg.as_str() {
        "ll" => Some((vec![30, 20, 10], Mode::Avl)),
        "rr" => Some((vec![10, 20, 30], Mode::Avl)),
        "lr" => Some((vec![30, 10, 20], Mode::Avl)),
        "rl" => Some((vec![10, 30, 20], Mode::Avl)),
        "bug" => Some((vec![30, 10, 20], Mode::Single)),
        "rotate" => Some((vec![50, 30, 70, 20, 40, 10], Mode::Avl)),
        "double" => Some((vec![40, 20, 60, 50, 70, 55], Mode::Avl)),
        "seq" => Some(((1..=15).collect(), Mode::Avl)),
        "seq_plain" => Some(((1..=15).collect(), Mode::Plain)),
        _ => None,
    };
    if let Some((keys, mode)) = small {
        let (root, cx) = build(&keys, mode, Tracer::new());
        println!("{keys:?}: root {}, height {}, {} rotation(s), {} comparisons",
            root.as_ref().unwrap().key, height(&root), cx.rotations, cx.cmps);
        return;
    }
    match arg.as_str() {
        "remove" => {
            let mut root = thinnest(5, &mut 0);
            let mut cx = Cx::new(Mode::Avl, Tracer::new());
            trace_tree(&root, None, &cx);
            println!("12 nodes, height {}", height(&root));
            remove(&mut root, 12, None, &mut cx);
            check(&root, None, None);
            println!("remove(12): height {}, {} rotations", height(&root), cx.rotations);
        }
        "limit" => {
            println!("{:>7} {:>10}", "height", "min nodes");
            let (mut a, mut b) = (0u64, 1u64); // heights 0 and 1
            for h in 1..=43 {
                if h <= 6 || h == 28 || h == 43 { println!("{h:>7} {b:>10}"); }
                (a, b) = (b, a + b + 1);
            }
        }
        "test" => {
            let (mut root, mut cx, mut model) = (None, Cx::new(Mode::Avl, Tracer::off()), BTreeSet::new());
            let mut s = 88172645463325252u64;
            for step in 0..200_000 {
                s ^= s << 13; s ^= s >> 7; s ^= s << 17;
                let key = (s >> 20) as u32 % 1000;
                if s & 1 == 0 {
                    insert(&mut root, key, None, &mut cx);
                    model.insert(key);
                } else {
                    remove(&mut root, key, None, &mut cx);
                    model.remove(&key);
                }
                assert_eq!(contains(&root, key), model.contains(&key));
                if step % 10 == 0 { check(&root, None, None); }
            }
            println!("200000 random inserts and removes: order, heights and balance ok");
        }
        "scale" => {
            println!("{:>9} {:>9} {:>7} {:>10} {:>17}", "n", "input", "height", "avg depth", "rotations/insert");
            for n in [1_000u32, 1_000_000] {
                for (name, keys) in [("sorted", (0..n).collect()), ("shuffled", shuffled(n))] {
                    let (root, cx) = build(&keys, Mode::Avl, Tracer::off());
                    println!("{n:>9} {name:>9} {:>7} {:>10.1} {:>17.2}", height(&root),
                        depth_sum(&root, 1) as f64 / n as f64, cx.rotations as f64 / n as f64);
                }
            }
            let (root, _) = build(&shuffled(1_000_000), Mode::Plain, Tracer::off());
            println!("{:>9} {:>9} {:>7} {:>10.1} {:>17}", 1_000_000, "no fix", height(&root),
                depth_sum(&root, 1) as f64 / 1e6, "0");
        }
        "sorted" => {
            println!("{:>7} {:>12} {:>12}", "n", "plain BST", "AVL");
            for n in [2_500u32, 5_000, 10_000] {
                let keys: Vec<u32> = (0..n).collect();
                let ms = [Mode::Plain, Mode::Avl].map(|m| {
                    let t0 = Instant::now();
                    black_box(build(&keys, m, Tracer::off()).1.cmps);
                    t0.elapsed().as_secs_f64() * 1e3
                });
                println!("{n:>7} {:>9.1} ms {:>9.1} ms", ms[0], ms[1]);
            }
        }
        "time" => {
            let n = 1_000_000;
            let keys = shuffled(n);
            let timed = |name: &str, f: &mut dyn FnMut()| {
                let t0 = Instant::now();
                f();
                println!("{name:<28} {:>6.0} ns", t0.elapsed().as_nanos() as f64 / n as f64);
            };
            let (mut avl, mut plain, mut bt) = (None, None, BTreeSet::new());
            println!("per insert, {n} shuffled keys");
            timed("  plain BST", &mut || plain = build(&keys, Mode::Plain, Tracer::off()).0);
            timed("  AVL", &mut || avl = build(&keys, Mode::Avl, Tracer::off()).0);
            timed("  BTreeSet", &mut || for &k in &keys { bt.insert(k); });
            println!("per lookup");
            let mut hits = 0;
            timed("  plain BST", &mut || for &k in keys.iter().rev() { hits += contains(&plain, k) as u32; });
            timed("  AVL", &mut || for &k in keys.iter().rev() { hits += contains(&avl, k) as u32; });
            timed("  BTreeSet", &mut || for &k in keys.iter().rev() { hits += bt.contains(&k) as u32; });
            assert_eq!(hits, 3 * n);
        }
        _ => eprintln!("modes: ll rr lr rl bug rotate double seq seq_plain remove limit test scale sorted time"),
    }
}
```

- `fix` updates the height and handles all four rotation cases.
- In a rotation, update the old top first: it is the lower node now.

---

## Straight lines: one rotation

```sh
./avl ll > out/ll.txt; grep -v TRACE out/ll.txt
./avl rr > out/rr.txt; grep -v TRACE out/rr.txt
```

```output
$ ./avl ll > out/ll.txt; grep -v TRACE out/ll.txt
[30, 20, 10]: root 20, height 2, 1 rotation(s), 3 comparisons

$ ./avl rr > out/rr.txt; grep -v TRACE out/rr.txt
[10, 20, 30]: root 20, height 2, 1 rotation(s), 3 comparisons
```

- 30, 20, 10: rotate right. 10, 20, 30: rotate left.
- Both end with 20 as the root and height 2.

---

## A bend: two rotations

```sh
./avl bug > out/bug.txt; grep -v TRACE out/bug.txt
./avl lr > out/lr.txt; grep -v TRACE out/lr.txt
./avl rl > out/rl.txt; grep -v TRACE out/rl.txt
```

```output
$ ./avl bug > out/bug.txt; grep -v TRACE out/bug.txt
[30, 10, 20]: root 10, height 3, 1 rotation(s), 3 comparisons

$ ./avl lr > out/lr.txt; grep -v TRACE out/lr.txt
[30, 10, 20]: root 20, height 2, 2 rotation(s), 3 comparisons

$ ./avl rl > out/rl.txt; grep -v TRACE out/rl.txt
[10, 30, 20]: root 20, height 2, 2 rotation(s), 3 comparisons
```

- `bug` uses a single rotation for 30, 10, 20: the height stays 3, the tree is only mirrored.
- `lr` and `rl` rotate the child first, then the node.

---

## The trace of a double rotation

```sh
tail -n 8 out/lr.txt
```

```output
$ tail -n 8 out/lr.txt
TRACE {"op":"bal","node":30,"bf":-2}
TRACE {"op":"rot","dir":"left","parent":30,"down":10,"top":20,"moved":null}
TRACE {"op":"bal","node":10,"bf":0}
TRACE {"op":"bal","node":20,"bf":-1}
TRACE {"op":"rot","dir":"right","parent":null,"down":30,"top":20,"moved":null}
TRACE {"op":"bal","node":30,"bf":0}
TRACE {"op":"bal","node":20,"bf":0}
[30, 10, 20]: root 20, height 2, 2 rotation(s), 3 comparisons
```

- `bal` is height(right) - height(left).
- `rot` names the node that goes `down`, the one that comes to the `top`, and the subtree that `moved`.
- The video replays exactly these lines.

---

## Rotations inside a larger tree

```sh
./avl rotate > out/rotate.txt; grep -v TRACE out/rotate.txt
./avl double > out/double.txt; grep -v TRACE out/double.txt
```

```output
$ ./avl rotate > out/rotate.txt; grep -v TRACE out/rotate.txt
[50, 30, 70, 20, 40, 10]: root 30, height 3, 1 rotation(s), 9 comparisons

$ ./avl double > out/double.txt; grep -v TRACE out/double.txt
[40, 20, 60, 50, 70, 55]: root 50, height 3, 2 rotation(s), 9 comparisons
```

- `rotate`: 40 moves from the right of 30 to the left of 50.
- `double`: inserting 55 needs both rotations; the height is 3 before and after.

---

## 1 to 15 in order

```sh
./avl seq > out/seq.txt; grep -v TRACE out/seq.txt
./avl seq_plain > out/seq_plain.txt; grep -v TRACE out/seq_plain.txt
grep -c '"rot"' out/seq.txt
```

```output
$ ./avl seq > out/seq.txt; grep -v TRACE out/seq.txt
[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]: root 8, height 4, 11 rotation(s), 45 comparisons

$ ./avl seq_plain > out/seq_plain.txt; grep -v TRACE out/seq_plain.txt
[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]: root 1, height 15, 0 rotation(s), 105 comparisons

$ grep -c '"rot"' out/seq.txt
11
```

- The worst input for a plain tree: height 15, 105 comparisons.
- AVL: a perfect tree of height 4, after 11 left rotations and 45 comparisons.

---

## Deleting can cascade

```sh
./avl remove > out/remove.txt; grep -v TRACE out/remove.txt
```

```output
$ ./avl remove > out/remove.txt; grep -v TRACE out/remove.txt
12 nodes, height 5
remove(12): height 4, 2 rotations
```

- The thinnest AVL tree of height 5 has 12 nodes. Removing one key on the short side needs two rotations.
- An insert needs at most one repair (single or double); a delete can need one per level.

---

## How deep can it get?

```sh
./avl limit
```

```output
$ ./avl limit
 height  min nodes
      1          1
      2          2
      3          4
      4          7
      5         12
      6         20
     28     832039
     43 1134903169
```

- Minimum nodes for a height: N(h) = N(h-1) + N(h-2) + 1.
- Height 28 needs at least 832,039 nodes, so a million keys never go deeper than 28 levels.

---

## Test it

```sh
./avl test
```

```output
$ ./avl test
200000 random inserts and removes: order, heights and balance ok
```

- Compares with a `BTreeSet` and checks order, stored heights and balance of every node.
- Lookups alone do not find a balancing bug: they stay correct in a deep tree.

---

## Scale

```sh
./avl scale
./avl sorted
```

```output
$ ./avl scale
        n     input  height  avg depth  rotations/insert
     1000    sorted      10        9.0              0.99
     1000  shuffled      12        9.2              0.68
  1000000    sorted      20       19.0              1.00
  1000000  shuffled      24       19.3              0.70
  1000000    no fix      53       26.6                 0

$ ./avl sorted
      n    plain BST          AVL
   2500     111.8 ms       0.4 ms
   5000     488.9 ms       1.1 ms
  10000    2086.7 ms       1.7 ms
```

- Measured on a small VPS. "no fix" is the same tree without rotations.
- About 0.7 rotations per insert for shuffled keys, 1 for sorted keys.
- 10,000 sorted keys: about 2 seconds without balancing, under 2 ms with it.

---

## Against std

```sh
./avl time
```

```output
$ ./avl time
per insert, 1000000 shuffled keys
  plain BST                    1535 ns
  AVL                          1375 ns
  BTreeSet                      338 ns
per lookup
  plain BST                    1177 ns
  AVL                           867 ns
  BTreeSet                      358 ns
```

- Measured on a small VPS; timings vary between runs.
- With shuffled keys the AVL tree is only a little faster than the plain tree.
- `BTreeSet` stores many keys per node: fewer allocations and cache misses.

---

## Cheat sheet

- Rule: the two subtrees of every node differ by at most one level.
- Height at most about 1.44 log2 n, for any input.
- +2 and the right child leans right (or 0): rotate left. Leans left: rotate the child right first.
- -2: the mirror image.
- Update heights from the bottom up: old top first, then new top.
- Stop going up when the height of a subtree did not change.
- Test the invariant, not only the lookups.
- For an ordinary sorted map in Rust: `BTreeMap`.

Next: tries, graphs and more in the next plan; **cpp21_exceptions** continues the C++ track.
