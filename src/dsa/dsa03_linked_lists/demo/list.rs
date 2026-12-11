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
