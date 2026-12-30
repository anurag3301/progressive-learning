## What you need

A Linux shell with rustc (these outputs are from **rustc 1.75** on Ubuntu 24.04, measured on a small VPS). No crates.

The program includes the small trace helper of this series. Put it at `../../_common/trace.rs`, seen from `rb.rs`, or change the `#[path]` line.

```sh
rustc --version
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

---

## The trace helper

It only prints lines that the animation replays. `NO_TRACE=1` turns it off.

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

## The tree

```rust rb.rs
// dsa11: a red-black tree (insert and lookup), std only. Nodes live in a Vec and point to each
// other by index. Prints one TRACE line per comparison, link, colour change and rotation.
use std::collections::BTreeSet;
use std::hint::black_box;
use std::time::Instant;

#[path = "../../_common/trace.rs"]
mod trace;
use trace::Tracer;

const NIL: usize = usize::MAX;
const LEFT: usize = 0;
const RIGHT: usize = 1;

#[derive(Clone, Copy, PartialEq, Debug)]
enum Color {
    Red,
    Black,
}
use Color::{Black, Red};

struct Node {
    key: u32,
    color: Color,
    parent: usize,
    child: [usize; 2], // left, right
}

struct Tree {
    nodes: Vec<Node>,
    root: usize,
    rotations: u64,
    recolors: u64, // how often the "red uncle" case ran
    tr: Tracer,
}

impl Tree {
    fn new(tr: Tracer) -> Self {
        Tree { nodes: Vec::new(), root: NIL, rotations: 0, recolors: 0, tr }
    }

    fn name(&self, n: usize) -> String {
        if n == NIL { "null".into() } else { self.nodes[n].key.to_string() }
    }

    fn is_red(&self, n: usize) -> bool {
        n != NIL && self.nodes[n].color == Red
    }

    fn paint(&mut self, n: usize, color: Color) {
        if self.nodes[n].color != color {
            self.nodes[n].color = color;
            if self.tr.on { println!("TRACE {{\"op\":\"color\",\"node\":{},\"to\":\"{color:?}\"}}", self.nodes[n].key); }
        }
    }

    /// Which side of its parent is n on?
    fn side(&self, n: usize) -> usize {
        if self.nodes[self.nodes[n].parent].child[LEFT] == n { LEFT } else { RIGHT }
    }

    /// Hang `n` where `old` was, below `parent`.
    fn hang(&mut self, parent: usize, old: usize, n: usize) {
        if parent == NIL {
            self.root = n;
        } else {
            let s = if self.nodes[parent].child[LEFT] == old { LEFT } else { RIGHT };
            self.nodes[parent].child[s] = n;
        }
        self.nodes[n].parent = parent;
    }

    /// `old` goes down to `side`, its child on the other side comes up. As in the AVL tree.
    fn rotate(&mut self, old: usize, side: usize) {
        let top = self.nodes[old].child[1 - side];
        let middle = self.nodes[top].child[side];
        let parent = self.nodes[old].parent;
        self.rotations += 1;
        if self.tr.on {
            println!("TRACE {{\"op\":\"rot\",\"parent\":{},\"down\":{},\"top\":{},\"moved\":{}}}",
                self.name(parent), self.name(old), self.name(top), self.name(middle));
        }
        self.hang(parent, old, top);
        self.nodes[old].child[1 - side] = middle;
        if middle != NIL { self.nodes[middle].parent = old; }
        self.nodes[top].child[side] = old;
        self.nodes[old].parent = top;
    }

    fn insert(&mut self, key: u32) -> bool {
        let (mut parent, mut at, mut side) = (NIL, self.root, LEFT);
        while at != NIL {
            let k = self.nodes[at].key;
            if self.tr.on { println!("TRACE {{\"op\":\"cmp\",\"key\":{key},\"at\":{k}}}"); }
            if key == k { return false; }
            parent = at;
            side = if key < k { LEFT } else { RIGHT };
            at = self.nodes[at].child[side];
        }
        let n = self.nodes.len();
        self.nodes.push(Node { key, color: Red, parent, child: [NIL, NIL] }); // new ones are red
        if parent == NIL { self.root = n } else { self.nodes[parent].child[side] = n }
        if self.tr.on { println!("TRACE {{\"op\":\"link\",\"parent\":{},\"child\":{key}}}", self.name(parent)); }
        self.repair(n);
        true
    }

    /// n is red. As long as its parent is red too, there is something to repair.
    fn repair(&mut self, mut n: usize) {
        while self.is_red(self.nodes[n].parent) {
            let mut parent = self.nodes[n].parent;
            let grandpa = self.nodes[parent].parent; // exists: a red node is never the root
            let side = self.side(parent);
            let uncle = self.nodes[grandpa].child[1 - side];
            if self.is_red(uncle) {
                // red uncle: only paint, then look again further up
                self.recolors += 1;
                self.paint(parent, Black);
                self.paint(uncle, Black);
                self.paint(grandpa, Red);
                n = grandpa;
            } else {
                if self.side(n) != side {
                    self.rotate(parent, side); // a bend: make it straight first
                    parent = n;
                }
                self.rotate(grandpa, 1 - side);
                self.paint(parent, Black);
                self.paint(grandpa, Red);
                break;
            }
        }
        self.paint(self.root, Black);
    }

    fn contains(&self, key: u32) -> bool {
        let mut at = self.root;
        while at != NIL {
            let n = &self.nodes[at];
            if n.key == key { return true; }
            at = n.child[if key < n.key { LEFT } else { RIGHT }];
        }
        false
    }

    /// Checks all the rules; returns (black nodes on every way down, shortest way, longest way).
    fn check(&self, n: usize, lo: Option<u32>, hi: Option<u32>) -> (u32, u32, u32) {
        if n == NIL { return (0, 0, 0); }
        let x = &self.nodes[n];
        assert!(lo.map_or(true, |lo| x.key > lo) && hi.map_or(true, |hi| x.key < hi));
        assert!(!(x.color == Red && x.child.iter().any(|&c| self.is_red(c))), "red below red");
        let (l, r) = (self.check(x.child[LEFT], lo, Some(x.key)), self.check(x.child[RIGHT], Some(x.key), hi));
        assert_eq!(l.0, r.0, "not the same number of black nodes");
        (l.0 + (x.color == Black) as u32, 1 + l.1.min(r.1), 1 + l.2.max(r.2))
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

fn build(keys: &[u32], tr: Tracer) -> Tree {
    let mut t = Tree::new(tr);
    for &k in keys { t.insert(k); }
    t
}

fn main() {
    let arg = std::env::args().nth(1).unwrap_or_default();
    let small: Option<Vec<u32>> = match arg.as_str() {
        "uncle" => Some(vec![40, 20, 60, 10]),
        "line" => Some(vec![30, 20, 10]),
        "bend" => Some(vec![30, 10, 20]),
        "seq" => Some((1..=15).collect()),
        _ => None,
    };
    if let Some(keys) = small {
        let t = build(&keys, Tracer::new());
        let (black, short, long) = t.check(t.root, None, None);
        println!("{keys:?}: {} rotations, {} times only paint, {black} black on every way, shortest {short}, longest {long}",
            t.rotations, t.recolors);
        return;
    }
    match arg.as_str() {
        "test" => {
            let (mut t, mut model) = (Tree::new(Tracer::off()), BTreeSet::new());
            let mut s = 88172645463325252u64;
            for step in 0..100_000 {
                s ^= s << 13; s ^= s >> 7; s ^= s << 17;
                let key = (s >> 20) as u32 % 50_000;
                assert_eq!(t.insert(key), model.insert(key));
                let probe = (s >> 40) as u32 % 50_000;
                assert_eq!(t.contains(probe), model.contains(&probe));
                if step % 1000 == 0 { t.check(t.root, None, None); }
            }
            t.check(t.root, None, None);
            println!("100000 random inserts: order, colours and black counts ok");
        }
        "scale" => {
            println!("{:>9} {:>9} {:>9} {:>9} {:>17} {:>11}", "n", "input", "shortest", "longest", "rotations/insert", "ns/insert");
            let n = 1_000_000;
            for (name, keys) in [("sorted", (0..n).collect()), ("shuffled", shuffled(n))] {
                let t0 = Instant::now();
                let t = black_box(build(&keys, Tracer::off()));
                let ns = t0.elapsed().as_nanos() as f64 / n as f64;
                let (_, short, long) = t.check(t.root, None, None);
                println!("{n:>9} {name:>9} {short:>9} {long:>9} {:>17.2} {ns:>11.0}", t.rotations as f64 / n as f64);
            }
        }
        _ => eprintln!("modes: uncle line bend seq test scale"),
    }
}
```

```sh
rustc -O --edition 2021 rb.rs -o rb
```

- the nodes live in a `Vec` and point to each other by index, so a node can also know its parent
- `insert` is the search tree insert you know, and the new node is red
- `repair` is the whole idea: red uncle, paint and climb. Else rotate and stop
- `check` walks the whole tree and tests every rule

---

## A red uncle: only paint

```sh
mkdir -p out
./rb uncle > out/uncle.txt; grep -v TRACE out/uncle.txt
cat out/uncle.txt
```

```output
TRACE {"op":"link","parent":null,"child":40}
TRACE {"op":"color","node":40,"to":"Black"}
TRACE {"op":"cmp","key":20,"at":40}
TRACE {"op":"link","parent":40,"child":20}
TRACE {"op":"cmp","key":60,"at":40}
TRACE {"op":"link","parent":40,"child":60}
TRACE {"op":"cmp","key":10,"at":40}
TRACE {"op":"cmp","key":10,"at":20}
TRACE {"op":"link","parent":20,"child":10}
TRACE {"op":"color","node":20,"to":"Black"}
TRACE {"op":"color","node":60,"to":"Black"}
TRACE {"op":"color","node":40,"to":"Red"}
TRACE {"op":"color","node":40,"to":"Black"}
[40, 20, 60, 10]: 0 rotations, 1 times only paint, 2 black on every way, shortest 2, longest 3
```

- the last five trace lines: `10` is linked below the red `20`, then only colours change
- `40` turns red, and then black again, because it's the root

---

## A black uncle: rotate

```sh
./rb line > out/line.txt; grep -v TRACE out/line.txt
./rb bend > out/bend.txt; grep -v TRACE out/bend.txt
tail -n 7 out/bend.txt
```

(the two summary lines first, then the trace of the bend)

```output
[30, 20, 10]: 1 rotations, 0 times only paint, 1 black on every way, shortest 2, longest 2
```

```output
[30, 10, 20]: 2 rotations, 0 times only paint, 1 black on every way, shortest 2, longest 2
```

```output
TRACE {"op":"cmp","key":20,"at":10}
TRACE {"op":"link","parent":10,"child":20}
TRACE {"op":"rot","parent":30,"down":10,"top":20,"moved":null}
TRACE {"op":"rot","parent":null,"down":30,"top":20,"moved":null}
TRACE {"op":"color","node":20,"to":"Black"}
TRACE {"op":"color","node":30,"to":"Red"}
[30, 10, 20]: 2 rotations, 0 times only paint, 1 black on every way, shortest 2, longest 2
```

- a missing uncle counts as black
- a straight line needs one rotation, a bend needs two, as in the AVL tree
- after the rotation, the new top is black, so nothing further up changes

---

## One to fifteen, in order

```sh
./rb seq > out/seq.txt; grep -v TRACE out/seq.txt
```

```output
[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]: 9 rotations, 8 times only paint, 3 black on every way, shortest 3, longest 6
```

- the shortest way down has 3 nodes, the longest has 6: exactly the "at most twice" limit
- the AVL tree has 4 levels for the same numbers, after 11 rotations

---

## Does it always hold?

```sh
./rb test
```

```output
100000 random inserts: order, colours and black counts ok
```

- every insert and lookup is compared with Rust's `BTreeSet`
- the rules are checked again and again on the way

---

## A million numbers

The AVL program is `avl.rs` from the last video.

```sh
./rb scale
rustc -O --edition 2021 ../../dsa10_avl_trees/demo/avl.rs -o avl
./avl scale
```

```output
        n     input  shortest   longest  rotations/insert   ns/insert
  1000000    sorted        19        37              1.00         415
  1000000  shuffled        16        24              0.58         937
```

```output
        n     input  height  avg depth  rotations/insert
     1000    sorted      10        9.0              0.99
     1000  shuffled      12        9.2              0.68
  1000000    sorted      20       19.0              1.00
  1000000  shuffled      24       19.3              0.70
  1000000    no fix      53       26.6                 0
```

- shuffled: both are 24 levels deep, and red-black rotates less (0.58 against 0.70 per insert)
- sorted: 37 levels against 20
- a plain search tree would need a million levels for sorted input

---

## Cheat sheet

- no red node has a red child
- every way down has the same number of black nodes
- so the longest way is at most twice the shortest
- a new node is red
- red parent, red uncle: paint parent and uncle black, grandparent red, continue there
- red parent, black uncle: rotate (twice for a bend), swap colours, done
- an insert needs at most two rotations
- used in the Linux kernel (`lib/rbtree.c`) and in libstdc++ (`std::map`, `std::set`)

Next: **dsa12_b_trees**, many numbers in one node
