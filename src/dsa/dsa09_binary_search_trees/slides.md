<!-- Code slides for the course page. Output blocks are copied from demo/out.txt. -->

## What you need

- `rustc` 1.75 or newer; standard library only, no crates.
- `bst.rs` from the next slide, and the shared trace helper `src/dsa/_common/trace.rs` from the repo (the `#[path]` line in `bst.rs` points at it).
- Everything ran on a small VPS (Ubuntu 24.04, 2 vCPU Xeon E5-2680 v4).

```sh
mkdir -p out
rustc -O --edition 2021 bst.rs -o bst
```

```output
$ rustc --version
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

---

## The whole program

One file with the tree, the traces and all the demo modes. The next slides walk through the parts.

```rust bst.rs
// dsa09: an unbalanced binary search tree, std only. Prints one TRACE line per
// comparison and per pointer change (keys are unique, so a key names its node).
use std::cmp::Ordering::{Equal, Greater, Less};
use std::collections::{BTreeSet, HashSet};
use std::hint::black_box;
use std::time::Instant;

#[path = "../../_common/trace.rs"]
mod trace;
use trace::Tracer;

type Link = Option<Box<Node>>;

struct Node {
    key: u32,
    left: Link,
    right: Link,
}

struct Bst {
    root: Link,
    len: usize,
    cmps: u64,
    tr: Tracer,
}

fn show(k: Option<u32>) -> String {
    k.map_or("null".to_string(), |k| k.to_string())
}

impl Bst {
    fn new(tr: Tracer) -> Self {
        Bst { root: None, len: 0, cmps: 0, tr }
    }

    // trace helpers: which nodes were compared, linked, freed
    fn t_cmp(tr: &Tracer, key: u32, at: u32) {
        if tr.on { println!("TRACE {{\"op\":\"cmp\",\"key\":{key},\"at\":{at}}}"); }
    }
    fn t_link(tr: &Tracer, parent: Option<u32>, child: u32) {
        if tr.on { println!("TRACE {{\"op\":\"link\",\"parent\":{},\"child\":{child}}}", show(parent)); }
    }
    fn t_node(tr: &Tracer, op: &str, node: u32) {
        if tr.on { println!("TRACE {{\"op\":\"{op}\",\"node\":{node}}}"); }
    }

    fn insert(&mut self, key: u32) -> bool {
        let mut parent = None;
        let mut link = &mut self.root;
        while let Some(node) = link {
            self.cmps += 1;
            Self::t_cmp(&self.tr, key, node.key);
            parent = Some(node.key);
            link = match key.cmp(&node.key) {
                Less => &mut node.left,
                Greater => &mut node.right,
                Equal => return false, // already there
            };
        }
        *link = Some(Box::new(Node { key, left: None, right: None }));
        self.len += 1;
        Self::t_link(&self.tr, parent, key);
        true
    }

    fn contains(&mut self, key: u32) -> bool {
        let mut link = &self.root;
        while let Some(node) = link {
            self.cmps += 1;
            Self::t_cmp(&self.tr, key, node.key);
            link = match key.cmp(&node.key) {
                Less => &node.left,
                Greater => &node.right,
                Equal => return true,
            };
        }
        false
    }

    fn remove(&mut self, key: u32) -> bool {
        // 1. walk to the link that points at the node
        let mut parent = None;
        let mut link = &mut self.root;
        while link.as_ref().is_some_and(|n| n.key != key) {
            let node = link.as_mut().unwrap();
            Self::t_cmp(&self.tr, key, node.key);
            parent = Some(node.key);
            link = if key < node.key { &mut node.left } else { &mut node.right };
        }
        // 2. take the node out of its link
        let Some(mut old) = link.take() else { return false };
        Self::t_cmp(&self.tr, key, old.key);
        // 3. fill the hole
        *link = match (old.left.take(), old.right.take()) {
            (None, None) => None,
            (Some(child), None) | (None, Some(child)) => {
                Self::t_link(&self.tr, parent, child.key);
                Some(child)
            }
            (Some(left), Some(right)) => {
                let (mut next, rest) = Self::take_min(right, &self.tr);
                Self::t_link(&self.tr, parent, next.key);
                Self::t_link(&self.tr, Some(next.key), left.key);
                next.left = Some(left);
                if let Some(r) = &rest {
                    Self::t_link(&self.tr, Some(next.key), r.key);
                }
                next.right = rest;
                Some(next)
            }
        };
        self.len -= 1;
        Self::t_node(&self.tr, "free", key);
        true
    }

    /// Detach the smallest node of a subtree: (that node, what is left).
    fn take_min(mut top: Box<Node>, tr: &Tracer) -> (Box<Node>, Link) {
        Self::t_node(tr, "look", top.key);
        if top.left.is_none() {
            let rest = top.right.take();
            return (top, rest);
        }
        let mut parent = top.key;
        let mut link = &mut top.left;
        while link.as_ref().unwrap().left.is_some() {
            let node = link.as_mut().unwrap();
            Self::t_node(tr, "look", node.key);
            parent = node.key;
            link = &mut node.left;
        }
        let mut min = link.take().unwrap();
        Self::t_node(tr, "look", min.key);
        *link = min.right.take(); // its right child moves up
        if let Some(r) = link {
            Self::t_link(tr, Some(parent), r.key);
        }
        (min, Some(top))
    }

    /// In-order: left subtree, node, right subtree = sorted order.
    fn in_order(&self, visit: &mut impl FnMut(u32)) {
        fn go(link: &Link, tr: &Tracer, visit: &mut impl FnMut(u32)) {
            if let Some(n) = link {
                go(&n.left, tr, visit);
                Bst::t_node(tr, "visit", n.key);
                visit(n.key);
                go(&n.right, tr, visit);
            }
        }
        go(&self.root, &self.tr, visit)
    }

    /// Keys in lo..=hi, skipping subtrees that cannot contain any.
    fn range(&self, lo: u32, hi: u32, visit: &mut impl FnMut(u32)) {
        fn go(link: &Link, lo: u32, hi: u32, tr: &Tracer, visit: &mut impl FnMut(u32)) {
            if let Some(n) = link {
                Bst::t_node(tr, "look", n.key);
                if lo < n.key { go(&n.left, lo, hi, tr, visit); }
                if lo <= n.key && n.key <= hi {
                    Bst::t_node(tr, "visit", n.key);
                    visit(n.key);
                }
                if n.key < hi { go(&n.right, lo, hi, tr, visit); }
            }
        }
        go(&self.root, lo, hi, &self.tr, visit)
    }

    /// (height in nodes, sum of depths); a stack instead of recursion, because a
    /// degenerate tree is as deep as it has nodes.
    fn shape(&self) -> (usize, u64) {
        let (mut h, mut sum) = (0, 0);
        let mut todo = vec![(&self.root, 1usize)];
        while let Some((link, d)) = todo.pop() {
            if let Some(n) = link {
                h = h.max(d);
                sum += d as u64;
                todo.push((&n.left, d + 1));
                todo.push((&n.right, d + 1));
            }
        }
        (h, sum)
    }
}

impl Drop for Bst {
    // The automatic drop is recursive: one stack frame per level.
    fn drop(&mut self) {
        let mut todo = vec![self.root.take()];
        while let Some(link) = todo.pop() {
            if let Some(mut n) = link {
                todo.push(n.left.take());
                todo.push(n.right.take());
            }
        }
    }
}

// ------------------------------------------------------------ is it a BST?
fn naive_ok(link: &Link) -> bool {
    let Some(n) = link else { return true };
    n.left.as_ref().map_or(true, |l| l.key < n.key)
        && n.right.as_ref().map_or(true, |r| r.key > n.key)
        && naive_ok(&n.left)
        && naive_ok(&n.right)
}

fn really_ok(link: &Link, lo: Option<u32>, hi: Option<u32>) -> bool {
    let Some(n) = link else { return true };
    lo.map_or(true, |lo| n.key > lo)
        && hi.map_or(true, |hi| n.key < hi)
        && really_ok(&n.left, lo, Some(n.key))
        && really_ok(&n.right, Some(n.key), hi)
}

fn node(key: u32, left: Link, right: Link) -> Link {
    Some(Box::new(Node { key, left, right }))
}

// ------------------------------------------------------------ demo modes
const EX: [u32; 10] = [50, 30, 70, 20, 40, 60, 80, 35, 45, 65];

fn example() -> Bst {
    let mut t = Bst::new(Tracer::off());
    for k in EX { t.insert(k); }
    t.cmps = 0;
    t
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

fn list(t: &Bst) -> String {
    let mut out = Vec::new();
    t.in_order(&mut |k| out.push(k.to_string()));
    out.join(" ")
}

fn main() {
    let mode = std::env::args().nth(1).unwrap_or_default();
    match mode.as_str() {
        "build" => {
            let mut t = Bst::new(Tracer::new());
            for k in EX { t.insert(k); }
            println!("inserted {EX:?}");
            println!("{} nodes, height {}, {} comparisons", t.len, t.shape().0, t.cmps);
        }
        "search" => {
            let mut t = example();
            t.tr = Tracer::new();
            for k in [45, 62] {
                t.cmps = 0;
                let found = t.contains(k);
                println!("contains({k}) = {found}, {} comparisons", t.cmps);
            }
        }
        "remove" => {
            let mut t = example();
            for k in [20, 30, 50] {
                t.tr = Tracer::new();
                t.remove(k);
                t.tr = Tracer::off();
                println!("remove({k}): in order {}", list(&t));
            }
        }
        "walk" => {
            let mut t = example();
            t.tr = Tracer::new();
            println!("in order: {}", list(&t));
        }
        "range" => {
            let mut t = example();
            t.tr = Tracer::new();
            let mut out = Vec::new();
            t.range(42, 66, &mut |k| out.push(k));
            println!("range 42..=66: {out:?}");
        }
        "shape_sorted" | "shape_mixed" => {
            let keys = if mode == "shape_sorted" { [1, 2, 3, 4, 5, 6, 7] } else { [4, 2, 6, 1, 3, 5, 7] };
            let mut t = Bst::new(Tracer::new());
            for k in keys { t.insert(k); }
            println!("{keys:?}: height {}, {} comparisons", t.shape().0, t.cmps);
        }
        "check" => {
            // 60 sits in the left subtree of 50: wrong, but fine for its parent 30
            let bad = node(50, node(30, node(20, None, None), node(60, None, None)), node(70, None, None));
            println!("children only: {}", naive_ok(&bad));
            println!("with bounds:   {}", really_ok(&bad, None, None));
        }
        "depth" => {
            println!("{:>9} {:>7} {:>10} {:>8} {:>8}", "n", "height", "avg depth", "log2 n", "ratio");
            for n in [1_000u32, 10_000, 100_000, 1_000_000] {
                let mut t = Bst::new(Tracer::off());
                for k in shuffled(n) { t.insert(k); }
                let (h, sum) = t.shape();
                let (avg, lg) = (sum as f64 / n as f64, (n as f64).log2());
                println!("{n:>9} {h:>7} {avg:>10.1} {lg:>8.1} {:>8.2}", avg / lg);
            }
        }
        "sorted" => {
            println!("{:>7} {:>16} {:>16}", "n", "shuffled insert", "sorted insert");
            for n in [2_500u32, 5_000, 10_000, 20_000] {
                let mut ms = [0.0; 2];
                for (slot, keys) in [(0, shuffled(n)), (1, (0..n).collect())] {
                    let mut t = Bst::new(Tracer::off());
                    let t0 = Instant::now();
                    for k in keys { t.insert(k); }
                    ms[slot] = t0.elapsed().as_secs_f64() * 1e3;
                    black_box(t.len);
                }
                println!("{n:>7} {:>13.1} ms {:>13.1} ms", ms[0], ms[1]);
            }
        }
        "time" => {
            let n = 1_000_000;
            let keys = shuffled(n);
            let mut bst = Bst::new(Tracer::off());
            for &k in &keys { bst.insert(k); }
            let bt: BTreeSet<u32> = keys.iter().copied().collect();
            let hs: HashSet<u32> = keys.iter().copied().collect();
            let sorted: Vec<u32> = (0..n).collect();
            let probe: Vec<u32> = keys.iter().rev().step_by(2).copied().collect();
            println!("{} lookups in {n} keys", probe.len());
            let run = |name: &str, f: &mut dyn FnMut(u32) -> bool| {
                let t0 = Instant::now();
                let hits = probe.iter().filter(|&&k| f(k)).count();
                let ns = t0.elapsed().as_nanos() as f64 / probe.len() as f64;
                println!("{name:<22} {ns:>6.0} ns per lookup  ({hits} hits)");
            };
            run("our BST", &mut |k| bst.contains(k));
            run("Vec::binary_search", &mut |k| sorted.binary_search(&k).is_ok());
            run("BTreeSet", &mut |k| bt.contains(&k));
            run("HashSet", &mut |k| hs.contains(&k));
        }
        _ => eprintln!("modes: build search remove walk range shape_sorted shape_mixed check depth sorted time"),
    }
}
```

---

## insert

- `link` is a mutable reference to a slot (`Option<Box<Node>>`), not to a node, so the empty tree is not a special case.
- The `t_cmp` and `t_link` calls only print the trace.

```rust
fn insert(&mut self, key: u32) -> bool {
    let mut parent = None;
    let mut link = &mut self.root;
    while let Some(node) = link {
        self.cmps += 1;
        Self::t_cmp(&self.tr, key, node.key);
        parent = Some(node.key);
        link = match key.cmp(&node.key) {
            Less => &mut node.left,
            Greater => &mut node.right,
            Equal => return false, // already there
        };
    }
    *link = Some(Box::new(Node { key, left: None, right: None }));
    self.len += 1;
    Self::t_link(&self.tr, parent, key);
    true
}
```

```sh
./bst build > out/build.txt; grep -v TRACE out/build.txt
```

```output
$ ./bst build > out/build.txt; grep -v TRACE out/build.txt
inserted [50, 30, 70, 20, 40, 60, 80, 35, 45, 65]
10 nodes, height 4, 19 comparisons
```

---

## Search

- One path from the root: 4 comparisons for a hit (45) and 4 for a miss (62).
- The empty link where a search fails is where that key would be inserted.

```rust
fn contains(&mut self, key: u32) -> bool {
    let mut link = &self.root;
    while let Some(node) = link {
        self.cmps += 1;
        Self::t_cmp(&self.tr, key, node.key);
        link = match key.cmp(&node.key) {
            Less => &node.left,
            Greater => &node.right,
            Equal => return true,
        };
    }
    false
}
```

```sh
./bst search > out/search.txt; grep -v TRACE out/search.txt
```

```output
$ ./bst search > out/search.txt; grep -v TRACE out/search.txt
contains(45) = true, 4 comparisons
contains(62) = false, 4 comparisons
```

---

## In-order traversal and range queries

- In-order visits the keys in sorted order, in O(n).
- `range` skips subtrees that cannot contain a result: it looked at 7 of the 10 nodes here.

```rust
/// Keys in lo..=hi, skipping subtrees that cannot contain any.
fn range(&self, lo: u32, hi: u32, visit: &mut impl FnMut(u32)) {
    fn go(link: &Link, lo: u32, hi: u32, tr: &Tracer, visit: &mut impl FnMut(u32)) {
        if let Some(n) = link {
            Bst::t_node(tr, "look", n.key);
            if lo < n.key { go(&n.left, lo, hi, tr, visit); }
            if lo <= n.key && n.key <= hi {
                Bst::t_node(tr, "visit", n.key);
                visit(n.key);
            }
            if n.key < hi { go(&n.right, lo, hi, tr, visit); }
        }
    }
    go(&self.root, lo, hi, &self.tr, visit)
}
```

```sh
./bst walk > out/walk.txt; grep -v TRACE out/walk.txt
./bst range > out/range.txt; grep -v TRACE out/range.txt
```

```output
$ ./bst walk > out/walk.txt; grep -v TRACE out/walk.txt
in order: 20 30 35 40 45 50 60 65 70 80

$ ./bst range > out/range.txt; grep -v TRACE out/range.txt
range 42..=66: [45, 50, 60, 65]
```

---

## remove: the code

- No child: the slot stays empty. One child: it takes the slot.
- Two children: `take_min` detaches the successor (the smallest key on the right), which adopts both subtrees.

```rust
fn remove(&mut self, key: u32) -> bool {
    // 1. walk to the link that points at the node
    let mut parent = None;
    let mut link = &mut self.root;
    while link.as_ref().is_some_and(|n| n.key != key) {
        let node = link.as_mut().unwrap();
        Self::t_cmp(&self.tr, key, node.key);
        parent = Some(node.key);
        link = if key < node.key { &mut node.left } else { &mut node.right };
    }
    // 2. take the node out of its link
    let Some(mut old) = link.take() else { return false };
    Self::t_cmp(&self.tr, key, old.key);
    // 3. fill the hole
    *link = match (old.left.take(), old.right.take()) {
        (None, None) => None,
        (Some(child), None) | (None, Some(child)) => {
            Self::t_link(&self.tr, parent, child.key);
            Some(child)
        }
        (Some(left), Some(right)) => {
            let (mut next, rest) = Self::take_min(right, &self.tr);
            Self::t_link(&self.tr, parent, next.key);
            Self::t_link(&self.tr, Some(next.key), left.key);
            next.left = Some(left);
            if let Some(r) = &rest {
                Self::t_link(&self.tr, Some(next.key), r.key);
            }
            next.right = rest;
            Some(next)
        }
    };
    self.len -= 1;
    Self::t_node(&self.tr, "free", key);
    true
}
```

```rust
/// Detach the smallest node of a subtree: (that node, what is left).
fn take_min(mut top: Box<Node>, tr: &Tracer) -> (Box<Node>, Link) {
    Self::t_node(tr, "look", top.key);
    if top.left.is_none() {
        let rest = top.right.take();
        return (top, rest);
    }
    let mut parent = top.key;
    let mut link = &mut top.left;
    while link.as_ref().unwrap().left.is_some() {
        let node = link.as_mut().unwrap();
        Self::t_node(tr, "look", node.key);
        parent = node.key;
        link = &mut node.left;
    }
    let mut min = link.take().unwrap();
    Self::t_node(tr, "look", min.key);
    *link = min.right.take(); // its right child moves up
    if let Some(r) = link {
        Self::t_link(tr, Some(parent), r.key);
    }
    (min, Some(top))
}
```

---

## remove: the run

- The trace of `remove(50)` shows the four pointer changes: 65 moves up, 60 becomes the root and adopts 40 and 70.
- The keys stay sorted after every removal.

```sh
./bst remove > out/remove.txt; grep -v TRACE out/remove.txt
tail -n 12 out/remove.txt
```

```output
$ ./bst remove > out/remove.txt; grep -v TRACE out/remove.txt
remove(20): in order 30 35 40 45 50 60 65 70 80
remove(30): in order 35 40 45 50 60 65 70 80
remove(50): in order 35 40 45 60 65 70 80

$ tail -n 12 out/remove.txt
TRACE {"op":"link","parent":50,"child":40}
TRACE {"op":"free","node":30}
remove(30): in order 35 40 45 50 60 65 70 80
TRACE {"op":"cmp","key":50,"at":50}
TRACE {"op":"look","node":70}
TRACE {"op":"look","node":60}
TRACE {"op":"link","parent":70,"child":65}
TRACE {"op":"link","parent":null,"child":60}
TRACE {"op":"link","parent":60,"child":40}
TRACE {"op":"link","parent":60,"child":70}
TRACE {"op":"free","node":50}
remove(50): in order 35 40 45 60 65 70 80
```

---

## Insertion order decides the shape

- The same seven keys: height 3 in a mixed order, height 7 in sorted order.
- A sorted insert order turns the tree into a linked list.

```sh
./bst shape_mixed > out/shape_mixed.txt; grep -v TRACE out/shape_mixed.txt
./bst shape_sorted > out/shape_sorted.txt; grep -v TRACE out/shape_sorted.txt
```

```output
$ ./bst shape_mixed > out/shape_mixed.txt; grep -v TRACE out/shape_mixed.txt
[4, 2, 6, 1, 3, 5, 7]: height 3, 10 comparisons

$ ./bst shape_sorted > out/shape_sorted.txt; grep -v TRACE out/shape_sorted.txt
[1, 2, 3, 4, 5, 6, 7]: height 7, 21 comparisons
```

---

## What sorted input costs

Measured on a small VPS; the numbers vary between runs.

- Shuffled input: a few milliseconds. Sorted input: quadratic, seconds at 20,000 keys.
- `Bst` has its own `Drop` with an explicit list: the automatic one recurses once per level.

```rust
impl Drop for Bst {
    // The automatic drop is recursive: one stack frame per level.
    fn drop(&mut self) {
        let mut todo = vec![self.root.take()];
        while let Some(link) = todo.pop() {
            if let Some(mut n) = link {
                todo.push(n.left.take());
                todo.push(n.right.take());
            }
        }
    }
}
```

```sh
./bst sorted
```

```output
$ ./bst sorted
      n  shuffled insert    sorted insert
   2500           0.4 ms          18.0 ms
   5000           0.8 ms          78.1 ms
  10000           1.9 ms         639.0 ms
  20000           4.6 ms        3827.7 ms
```

---

## How deep is a random tree?

- Average depth 26.6 at a million keys; a perfect tree would need about 20 levels.
- Theory for random insertion: about 2 ln n, which is 1.39 log2 n.

```sh
./bst depth
```

```output
$ ./bst depth
        n  height  avg depth   log2 n    ratio
     1000      21       11.8     10.0     1.19
    10000      28       16.1     13.3     1.21
   100000      46       21.5     16.6     1.29
  1000000      53       26.6     19.9     1.33
```

---

## Lookup time against std

Measured on a small VPS, a million keys; the numbers vary.

- The tree does about 27 comparisons and the binary search about 20, but the tree is several times slower: most steps are a cache miss.
- `BTreeSet` keeps up to 11 keys side by side in each node.

```sh
./bst time
```

```output
$ ./bst time
500000 lookups in 1000000 keys
our BST                  1131 ns per lookup  (500000 hits)
Vec::binary_search        249 ns per lookup  (500000 hits)
BTreeSet                  289 ns per lookup  (500000 hits)
HashSet                    87 ns per lookup  (500000 hits)
```

---

## Is it a valid search tree?

- Comparing each node with its children is not enough: 60 can be a fine right child of 30 and still be on the wrong side of 50.
- The correct check passes a lower and an upper bound down.

```rust
fn naive_ok(link: &Link) -> bool {
    let Some(n) = link else { return true };
    n.left.as_ref().map_or(true, |l| l.key < n.key)
        && n.right.as_ref().map_or(true, |r| r.key > n.key)
        && naive_ok(&n.left)
        && naive_ok(&n.right)
}
```

```rust
fn really_ok(link: &Link, lo: Option<u32>, hi: Option<u32>) -> bool {
    let Some(n) = link else { return true };
    lo.map_or(true, |lo| n.key > lo)
        && hi.map_or(true, |hi| n.key < hi)
        && really_ok(&n.left, lo, Some(n.key))
        && really_ok(&n.right, Some(n.key), hi)
}
```

```sh
./bst check
```

```output
$ ./bst check
children only: true
with bounds:   false
```

---

## Cheat sheet

- Left subtree smaller, right subtree larger, at **every** node.
- Search, insert, delete: O(height), one path.
- In-order traversal: sorted output, O(n). Range query: about height + results.
- Delete with two children: replace the node with its in-order successor.
- Random insertion: average depth about 1.39 log2 n. Sorted insertion: a list.
- A deep tree can overflow the stack in a recursive drop.
- In production Rust use `BTreeMap`/`BTreeSet` for sorted data, `HashMap` when order does not matter.

Next: **dsa10**, self-balancing trees (AVL)
