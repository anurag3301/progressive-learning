//! dsa08: an array-backed binary heap, from scratch, with traces.
//!
//!   ./heap push [v..]     build a max-heap by pushing one value at a time (sift up)
//!   ./heap heapify [v..]  build it bottom-up in O(n) (sift down every parent)
//!   ./heap pop [v..]      heapify, then pop the max three times
//!   ./heap topk           the 4 largest values of a 12-value stream, with a min-heap
//!   ./heap count          comparisons: push-build vs heapify, and two ways to pop
//!   ./heap tasks          a priority queue with std's BinaryHeap (Reverse, ties)
//!   ./heap time           wall-clock times against std (run with NO_TRACE=1)
//!
//! Every trace call is guarded with `if tr.on`, so timing runs pay nothing for it.
#[path = "../../_common/trace.rs"]
mod trace;
use std::cmp::Reverse;
use std::collections::BinaryHeap;
use std::time::Instant;
use trace::Tracer;

#[derive(Default)]
struct Stats {
    cmps: u64,
    swaps: u64,
}

/// A max-heap over `less` (pass `|a, b| a > b` for a min-heap).
/// a[0] is the root; the children of i are 2i+1 and 2i+2; the parent is (i-1)/2.
struct Heap<T, F: Fn(&T, &T) -> bool> {
    a: Vec<T>,
    less: F,
    st: Stats,
}

impl<T: Copy, F: Fn(&T, &T) -> bool> Heap<T, F> {
    fn new(less: F) -> Self {
        Heap { a: Vec::new(), less, st: Stats::default() }
    }

    /// Move a[i] up while it is bigger than its parent.
    fn sift_up(&mut self, mut i: usize, tr: &Tracer) {
        while i > 0 {
            let p = (i - 1) / 2;
            if tr.on { tr.cmp(i, p); }
            self.st.cmps += 1;
            if !(self.less)(&self.a[p], &self.a[i]) {
                break; // parent >= child: done
            }
            self.a.swap(i, p);
            if tr.on { tr.swap(i, p); }
            self.st.swaps += 1;
            i = p;
        }
    }

    /// Move a[i] down while a child is bigger (only slots < end are in the heap).
    fn sift_down(&mut self, mut i: usize, end: usize, tr: &Tracer) {
        loop {
            let mut c = 2 * i + 1;
            if c >= end { break; }
            if c + 1 < end {
                if tr.on { tr.cmp(c, c + 1); }
                self.st.cmps += 1;
                if (self.less)(&self.a[c], &self.a[c + 1]) { c += 1; } // the bigger child
            }
            if tr.on { tr.cmp(i, c); }
            self.st.cmps += 1;
            if !(self.less)(&self.a[i], &self.a[c]) {
                break; // parent >= both children
            }
            self.a.swap(i, c);
            if tr.on { tr.swap(i, c); }
            self.st.swaps += 1;
            i = c;
        }
    }

    fn push(&mut self, v: T, tr: &Tracer) {
        self.a.push(v);
        let i = self.a.len() - 1;
        self.sift_up(i, tr);
    }

    fn pop(&mut self, tr: &Tracer) -> Option<T> {
        let n = self.a.len();
        if n == 0 { return None; }
        self.a.swap(0, n - 1); // the max goes to the last slot...
        if tr.on { tr.swap(0, n - 1); tr.mark(n - 1, "done"); }
        let top = self.a.pop(); // ...and leaves the heap
        self.sift_down(0, n - 1, tr);
        top
    }

    /// Pop like std does: walk the hole down to a leaf (one comparison per level),
    /// then sift the moved element back up (usually only a step or two).
    fn pop_bottom_up(&mut self) -> Option<T> {
        let n = self.a.len();
        if n == 0 { return None; }
        self.a.swap(0, n - 1);
        let top = self.a.pop();
        let end = n - 1;
        let mut i = 0;
        loop {
            let mut c = 2 * i + 1;
            if c >= end { break; }
            if c + 1 < end {
                self.st.cmps += 1;
                if (self.less)(&self.a[c], &self.a[c + 1]) { c += 1; }
            }
            self.a.swap(i, c); // no parent check on the way down
            i = c;
        }
        self.sift_up(i, &Tracer::off());
        top
    }

    /// Floyd's bottom-up build: sift down every parent, last one first. O(n).
    fn heapify(v: Vec<T>, less: F, tr: &Tracer) -> Self {
        let mut h = Heap { a: v, less, st: Stats::default() };
        let n = h.a.len();
        for i in (0..n / 2).rev() {
            if tr.on { tr.note(&format!("sift down slot {}", i)); }
            h.sift_down(i, n, tr);
        }
        h
    }
}

/// xorshift64: a fixed, repeatable input (not for anything secure).
struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        self.0
    }
}

fn args_or(def: &[i64]) -> Vec<i64> {
    let v: Vec<i64> = std::env::args().skip(2).filter_map(|s| s.parse().ok()).collect();
    if v.is_empty() { def.to_vec() } else { v }
}

const EX: [i64; 8] = [5, 2, 9, 1, 7, 3, 8, 6];

fn ms(t: Instant) -> f64 {
    t.elapsed().as_secs_f64() * 1e3
}

fn main() {
    let tr = Tracer::new();
    let mode = std::env::args().nth(1).unwrap_or_default();
    let max = |a: &i64, b: &i64| a < b; // "less": a max-heap
    match mode.as_str() {
        "push" => {
            let v = args_or(&EX);
            println!("input: {:?}", v);
            let mut h = Heap::new(max);
            for (k, &x) in v.iter().enumerate() {
                if tr.on { tr.note(&format!("push {}", x)); tr.mark(k, "base"); }
                h.push(x, &tr);
            }
            println!("heap:  {:?}", h.a);
            println!("{} comparisons, {} swaps", h.st.cmps, h.st.swaps);
        }
        "heapify" => {
            let v = args_or(&EX);
            println!("input: {:?}", v);
            let h = Heap::heapify(v, max, &tr);
            println!("heap:  {:?}", h.a);
            println!("{} comparisons, {} swaps", h.st.cmps, h.st.swaps);
        }
        "pop" => {
            let v = args_or(&EX);
            let mut h = Heap::heapify(v, max, &Tracer::off());
            println!("heap:  {:?}", h.a);
            for _ in 0..3 {
                if tr.on { tr.note("pop"); }
                let top = h.pop(&tr);
                println!("pop -> {:?}   heap: {:?}", top.unwrap(), h.a);
            }
            println!("{} comparisons, {} swaps", h.st.cmps, h.st.swaps);
        }
        "topk" => {
            // keep the k largest seen so far in a MIN-heap: its root is the one to beat
            let k = 4;
            let stream: [i64; 12] = [42, 7, 93, 18, 64, 3, 77, 51, 29, 88, 12, 70];
            println!("stream: {:?}", stream);
            let min = |a: &i64, b: &i64| a > b;
            let mut h = Heap::heapify(stream[..k].to_vec(), min, &Tracer::off());
            println!("first {} values, as a min-heap: {:?}", k, h.a);
            for &x in &stream[k..] {
                if tr.on { tr.note(&format!("next: {}", x)); tr.look(0); }
                h.st.cmps += 1;
                if x > h.a[0] {
                    h.a[0] = x; // replace the smallest of the top k...
                    if tr.on { tr.set(0, x); }
                    h.sift_down(0, k, &tr); // ...and restore the heap
                }
            }
            let mut top = h.a.clone();
            top.sort_unstable_by(|a, b| b.cmp(a));
            println!("top {}: {:?}", k, top);
            println!("{} comparisons, {} swaps", h.st.cmps, h.st.swaps);
        }
        "count" => {
            println!("building a heap of n values: comparisons");
            println!("{:>9} {:>8} {:>13} {:>13} {:>7}", "n", "input", "push each", "heapify", "2n");
            for &n in &[1_000usize, 100_000, 1_000_000] {
                for kind in ["random", "sorted"] {
                    let mut r = Rng(0x9E3779B97F4A7C15);
                    let v: Vec<i64> = if kind == "random" {
                        (0..n).map(|_| (r.next() >> 1) as i64).collect()
                    } else {
                        (0..n as i64).collect()
                    };
                    let mut p = Heap::new(max);
                    for &x in &v { p.push(x, &Tracer::off()); }
                    let h = Heap::heapify(v, max, &Tracer::off());
                    println!("{:>9} {:>8} {:>13} {:>13} {:>7}", n, kind, p.st.cmps, h.st.cmps, 2 * n);
                }
            }
            println!();
            let n = 1_000_000;
            let mut r = Rng(0x9E3779B97F4A7C15);
            let v: Vec<i64> = (0..n).map(|_| (r.next() >> 1) as i64).collect();
            let mut a = Heap::heapify(v.clone(), max, &Tracer::off());
            let mut b = Heap::heapify(v, max, &Tracer::off());
            a.st = Stats::default();
            b.st = Stats::default();
            while a.pop(&Tracer::off()).is_some() {}
            while b.pop_bottom_up().is_some() {}
            println!("popping all {} values: comparisons", n);
            println!("  sift down, check the parent each level: {:>9}", a.st.cmps);
            println!("  down to a leaf, then sift up (std):     {:>9}", b.st.cmps);
        }
        "tasks" => {
            // std's BinaryHeap is a max-heap. Highest priority first; among equal
            // priorities, the lowest sequence number (FIFO) via Reverse.
            let jobs = [(1, "backup"), (3, "page fault"), (2, "render"), (3, "keypress"), (1, "logrotate"), (2, "upload")];
            let mut q = BinaryHeap::new();
            let mut plain = BinaryHeap::new();
            for (seq, &(prio, name)) in jobs.iter().enumerate() {
                q.push((prio, Reverse(seq), name));
                plain.push((prio, name));
            }
            print!("by (priority, name):           ");
            while let Some((p, name)) = plain.pop() { print!("{}:{} ", p, name); }
            println!();
            print!("by (priority, Reverse(seq)):   ");
            while let Some((p, _, name)) = q.pop() { print!("{}:{} ", p, name); }
            println!();
            let mut m: BinaryHeap<Reverse<u32>> = [5, 1, 8, 3].into_iter().map(Reverse).collect();
            println!("min-heap with Reverse: peek = {:?}", m.peek().unwrap().0);
            m.push(Reverse(0));
            println!("after push(Reverse(0)): pop = {:?}", m.pop().unwrap().0);
            let sorted = BinaryHeap::from(vec![5, 2, 9, 1, 7, 3, 8, 6]).into_sorted_vec();
            println!("into_sorted_vec: {:?}", sorted);
        }
        "time" => {
            let n = 1_000_000;
            let mut r = Rng(0x9E3779B97F4A7C15);
            let v: Vec<i64> = (0..n).map(|_| (r.next() >> 1) as i64).collect();
            println!("n = {} random i64, times in ms (best of 3)", n);
            let best = |f: &mut dyn FnMut() -> f64| (0..3).map(|_| f()).fold(f64::MAX, f64::min);
            let t_push = best(&mut || {
                let t = Instant::now();
                let mut h = Heap::new(max);
                for &x in &v { h.push(x, &Tracer::off()); }
                ms(t)
            });
            let t_heapify = best(&mut || {
                let t = Instant::now();
                let h = Heap::heapify(v.clone(), max, &Tracer::off());
                std::hint::black_box(&h.a);
                ms(t)
            });
            let t_std_push = best(&mut || {
                let t = Instant::now();
                let mut h = BinaryHeap::new();
                for &x in &v { h.push(x); }
                std::hint::black_box(&h);
                ms(t)
            });
            let t_std_from = best(&mut || {
                let t = Instant::now();
                let h = BinaryHeap::from(v.clone());
                std::hint::black_box(&h);
                ms(t)
            });
            let t_pop = best(&mut || {
                let mut h = Heap::heapify(v.clone(), max, &Tracer::off());
                let t = Instant::now();
                while h.pop(&Tracer::off()).is_some() {}
                ms(t)
            });
            let t_pop_bu = best(&mut || {
                let mut h = Heap::heapify(v.clone(), max, &Tracer::off());
                let t = Instant::now();
                while h.pop_bottom_up().is_some() {}
                ms(t)
            });
            let t_std_pop = best(&mut || {
                let mut h = BinaryHeap::from(v.clone());
                let t = Instant::now();
                while h.pop().is_some() {}
                ms(t)
            });
            println!("  build: push one by one   ours {:7.1}   std {:7.1}", t_push, t_std_push);
            println!("  build: heapify / from()  ours {:7.1}   std {:7.1}", t_heapify, t_std_from);
            println!("  pop all: sift down       ours {:7.1}", t_pop);
            println!("  pop all: bottom-up       ours {:7.1}   std {:7.1}", t_pop_bu, t_std_pop);
            // top-k of a stream: a k-sized min-heap vs sorting everything
            let k = 10;
            let t_topk = best(&mut || {
                let t = Instant::now();
                let mut h: BinaryHeap<Reverse<i64>> = BinaryHeap::with_capacity(k + 1);
                for &x in &v {
                    if h.len() < k {
                        h.push(Reverse(x));
                    } else if x > h.peek().unwrap().0 {
                        *h.peek_mut().unwrap() = Reverse(x); // PeekMut sifts down on drop
                    }
                }
                std::hint::black_box(&h);
                ms(t)
            });
            let t_sort = best(&mut || {
                let t = Instant::now();
                let mut w = v.clone();
                w.sort_unstable_by(|a, b| b.cmp(a));
                std::hint::black_box(&w[..k]);
                ms(t)
            });
            println!("  top {} of {}: min-heap of size {} {:7.1}   sort everything {:7.1}", k, n, k, t_topk, t_sort);
        }
        _ => eprintln!("usage: heap push|heapify|pop|topk|count|tasks|time [values]"),
    }
}
