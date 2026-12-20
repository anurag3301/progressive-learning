<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` (std only, no Cargo). These outputs come from **rustc 1.75** on a small VPS (Ubuntu 24.04, 2 vCPU Xeon E5-2680 v4).

The demo includes the shared tracer `src/dsa/_common/trace.rs` (one `TRACE {json}` line per step; `NO_TRACE=1` silences it). Keep the repo layout so the `#[path]` in `heap.rs` finds it.

```sh
rustc --version
mkdir -p out
rustc -O --edition 2021 heap.rs -o heap
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

---

## heap.rs: a binary heap from scratch

One `Heap` type with a `less` function (max-heap with `a < b`, min-heap with `a > b`): `sift_up`, `sift_down`, `push`, `pop`, a bottom-up `pop_bottom_up` like std's, and Floyd's `heapify`. The modes below each run one experiment.

```rust heap.rs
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
```

---

## Push, one value at a time

Each push appends at the next free leaf and sifts it up. The trace lines go to `out/`; `grep -v TRACE` shows the summary.

```sh
./heap push > out/push.txt; grep -v TRACE out/push.txt
./heap push 1 2 3 4 5 6 7 8 > out/push_sorted.txt; grep -v TRACE out/push_sorted.txt
```

```output
input: [5, 2, 9, 1, 7, 3, 8, 6]
heap:  [9, 7, 8, 6, 2, 3, 5, 1]
10 comparisons, 4 swaps
input: [1, 2, 3, 4, 5, 6, 7, 8]
heap:  [8, 7, 6, 4, 3, 2, 5, 1]
13 comparisons, 13 swaps
```

- Random-looking input: 10 comparisons for 8 pushes; most pushes stop after one comparison.
- Sorted input is the worst case: every new value climbs to the root (13 swaps for 8 values).

---

## Heapify: build bottom-up in O(n)

Sift down every parent, from the last one (`n/2 - 1`) back to the root.

```sh
./heap heapify > out/heapify.txt; grep -v TRACE out/heapify.txt
```

```output
input: [5, 2, 9, 1, 7, 3, 8, 6]
heap:  [9, 7, 8, 6, 2, 3, 5, 1]
9 comparisons, 4 swaps
```

- Same heap as the push version for this input (a coincidence), with 9 comparisons instead of 10.
- Each `note` line in `out/heapify.txt` marks which slot is being sifted down.

---

## Pop: swap the root to the end, sift down

```sh
./heap pop > out/pop.txt; grep -v TRACE out/pop.txt
```

```output
heap:  [9, 7, 8, 6, 2, 3, 5, 1]
pop -> 9   heap: [8, 7, 5, 6, 2, 3, 1]
pop -> 8   heap: [7, 6, 5, 1, 2, 3]
pop -> 7   heap: [6, 3, 5, 1, 2]
21 comparisons, 9 swaps
```

- The pops return 9, 8, 7: the maximum each time.
- The element moved to the root comes from the bottom, so it usually sinks back down: up to 2 comparisons per level.

---

## Top k of a stream with a min-heap

Keep the k largest in a **min**-heap of size k: its root is the one to beat. A smaller value costs one comparison; a bigger one replaces the root and sifts down.

```sh
./heap topk > out/topk.txt; grep -v TRACE out/topk.txt
```

```output
stream: [42, 7, 93, 18, 64, 3, 77, 51, 29, 88, 12, 70]
first 4 values, as a min-heap: [7, 18, 93, 42]
top 4: [93, 88, 77, 70]
25 comparisons, 8 swaps
```

- 3, 29 and 12 were dropped after a single comparison each.
- Cost: O(n log k) time, O(k) memory.

---

## Counting comparisons at scale

```sh
./heap count | tee out/count.txt
```

```output
building a heap of n values: comparisons
        n    input     push each       heapify      2n
     1000   random          2267          1883    2000
     1000   sorted          7987          1982    2000
   100000   random        228685        188182  200000
   100000   sorted       1468946        199978  200000
  1000000   random       2280907       1881965 2000000
  1000000   sorted      17951445       1999974 2000000
```

- Random input: about 2.3 comparisons per push vs 1.9 per element for heapify.
- Sorted input: push-build grows like n log n (almost 18 million for a million values); heapify stays under 2n.
- Popping bottom-up (walk to a leaf, then sift up, as Rust's `BinaryHeap::pop` does) needs about half the comparisons.

---

## std's BinaryHeap: ties, Reverse, into_sorted_vec

```sh
./heap tasks | tee out/tasks.txt
```

```output
by (priority, name):           3:page fault 3:keypress 2:upload 2:render 1:logrotate 1:backup 
by (priority, Reverse(seq)):   3:page fault 3:keypress 2:render 2:upload 1:backup 1:logrotate 
min-heap with Reverse: peek = 1
after push(Reverse(0)): pop = 0
into_sorted_vec: [1, 2, 3, 5, 6, 7, 8, 9]
```

- A heap is not stable: with `(priority, name)` the ties are broken by the name.
- `(priority, Reverse(seq), job)` makes equal priorities come out first in, first out.
- `Reverse` turns the max-heap into a min-heap; `into_sorted_vec` is an in-place heapsort (ascending).

---

## Wall-clock time against std

Measured on a small VPS (best of 3); timings vary from run to run, so compare ratios.

```sh
NO_TRACE=1 ./heap time | tee out/time.txt
```

```output
n = 1000000 random i64, times in ms (best of 3)
  build: push one by one   ours    47.0   std    27.9
  build: heapify / from()  ours    36.3   std    14.2
  pop all: sift down       ours   231.4
  pop all: bottom-up       ours   177.6   std   176.8
  top 10 of 1000000: min-heap of size 10     4.2   sort everything    62.7
```

- std builds faster: its `sift_up` moves elements into a hole instead of swapping (one likely reason).
- Our bottom-up pop is much faster than the classic one, and close to std's in this run.
- Top 10 of a million with `peek_mut` on a 10-element min-heap is far faster than sorting everything.

---

## Cheat sheet

- Heap = complete binary tree in an array: children `2i+1`, `2i+2`, parent `(i-1)/2`; every parent >= its children.
- `push`: append, sift up. `pop`: swap root with the last slot, remove it, sift down. Both O(log n); peek O(1).
- Build from n values with heapify (sift down parents from `n/2 - 1` to 0): under 2n comparisons.
- Rust: `BinaryHeap` is a max-heap; `BinaryHeap::from(vec)` heapifies in O(n); `Reverse` gives a min-heap.
- `peek_mut` replaces the top with one sift down (it sifts when the guard is dropped).
- Not stable, not sorted when iterated, no decrease-key: add a sequence number; push again and skip stale entries.
- Top k of a stream: min-heap of size k, O(n log k), O(k) memory.

Next: **dsa09_binary_search_trees**, binary search trees: insert, search, delete, and what sorted input does to them.
