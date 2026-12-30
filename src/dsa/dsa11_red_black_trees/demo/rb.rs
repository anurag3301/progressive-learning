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
