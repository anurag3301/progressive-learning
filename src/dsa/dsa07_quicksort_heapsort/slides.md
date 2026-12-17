<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` (std only, no Cargo). These outputs come from **rustc 1.75** on a small VPS (Ubuntu 24.04, 2 vCPU Xeon E5-2680 v4).

The demo includes the shared tracer `src/dsa/_common/trace.rs` (one `TRACE {json}` line per step; `NO_TRACE=1` silences it). Keep the repo layout so the `#[path]` in `sort2.rs` finds it.

```sh
rustc --version
mkdir -p out
rustc -O --edition 2021 sort2.rs -o sort2
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

---

## sort2.rs: quicksort, heapsort and introsort

Lomuto quicksort with two pivot rules (last element, median of three), heapsort with `sift_down`, and an introsort that hands a range to heapsort after about 2 log2(n) levels. Every trace call is guarded by `if tr.on`.

```rust sort2.rs
//! dsa07: quicksort, heapsort and introsort, from scratch, with traces.
//!
//!   ./sort2 quick [v..]   trace quicksort (Lomuto, pivot = last element)
//!   ./sort2 med3 [v..]    trace quicksort, pivot = median of first, middle, last
//!   ./sort2 heap [v..]    trace heapsort (build a max-heap, then pop the max n-1 times)
//!   ./sort2 count         comparisons and recursion depth on bad inputs
//!   ./sort2 stable        are quicksort and heapsort stable?
//!   ./sort2 time          wall-clock times against std (run with NO_TRACE=1)
//!
//! Every trace call is guarded with `if tr.on`, so timing runs pay nothing for it.
#[path = "../../_common/trace.rs"]
mod trace;
use std::time::Instant;
use trace::Tracer;

#[derive(Default)]
struct Stats {
    cmps: u64,
    swaps: u64,
    depth: u32,     // deepest recursion level reached
    fallbacks: u32, // introsort: ranges handed to heapsort
}

#[derive(Clone, Copy, PartialEq)]
enum Pivot {
    Last,
    Med3,
}

/// Move the pivot to a[hi-1]. Med3: the median of a[lo], a[mid], a[hi-1].
fn choose_pivot<T: Copy, F: Fn(&T, &T) -> bool>(
    a: &mut [T], lo: usize, hi: usize, rule: Pivot, less: &F, tr: &Tracer, st: &mut Stats,
) {
    if rule == Pivot::Last || hi - lo < 3 {
        return;
    }
    let (x, y, z) = (lo, lo + (hi - lo) / 2, hi - 1);
    // sort the three candidates by index so that a[y] ends up the median
    for (p, q) in [(x, y), (y, z), (x, y)] {
        if tr.on { tr.cmp(p, q); }
        st.cmps += 1;
        if less(&a[q], &a[p]) {
            a.swap(p, q);
            if tr.on { tr.swap(p, q); }
            st.swaps += 1;
        }
    }
    a.swap(y, z); // the median goes to the pivot slot
    if tr.on { tr.swap(y, z); }
    st.swaps += 1;
}

/// Lomuto partition of a[lo..hi] around the pivot a[hi-1].
/// Invariant: a[lo..i] < pivot <= a[i..j]. Returns the pivot's final index.
fn partition<T: Copy, F: Fn(&T, &T) -> bool>(
    a: &mut [T], lo: usize, hi: usize, less: &F, tr: &Tracer, st: &mut Stats,
) -> usize {
    let p = hi - 1;
    if tr.on { tr.mark(p, "pivot"); tr.ptr("i", lo); }
    let mut i = lo;
    for j in lo..p {
        if tr.on { tr.ptr("j", j); tr.cmp(j, p); }
        st.cmps += 1;
        if less(&a[j], &a[p]) {
            if i != j {
                a.swap(i, j);
                if tr.on { tr.swap(i, j); }
                st.swaps += 1;
            }
            i += 1;
            if tr.on { tr.ptr("i", i); }
        }
    }
    if i != p {
        a.swap(i, p);
        if tr.on { tr.swap(i, p); }
        st.swaps += 1;
    }
    if tr.on { tr.mark(i, "done"); }
    i
}

fn quicksort<T: Copy, F: Fn(&T, &T) -> bool>(
    a: &mut [T], lo: usize, hi: usize, rule: Pivot, less: &F, tr: &Tracer, st: &mut Stats, depth: u32,
) {
    st.depth = st.depth.max(depth);
    if hi - lo < 2 {
        if hi - lo == 1 && tr.on { tr.mark(lo, "done"); }
        return;
    }
    if tr.on { tr.note(&format!("partition [{}..{})", lo, hi)); }
    choose_pivot(a, lo, hi, rule, less, tr, st);
    let m = partition(a, lo, hi, less, tr, st);
    quicksort(a, lo, m, rule, less, tr, st, depth + 1);
    quicksort(a, m + 1, hi, rule, less, tr, st, depth + 1);
}

/// Restore the max-heap property below `root`, in a[..end].
fn sift_down<T: Copy, F: Fn(&T, &T) -> bool>(
    a: &mut [T], mut root: usize, end: usize, less: &F, tr: &Tracer, st: &mut Stats,
) {
    loop {
        let mut child = 2 * root + 1;
        if child >= end {
            break;
        }
        if child + 1 < end {
            if tr.on { tr.cmp(child, child + 1); }
            st.cmps += 1;
            if less(&a[child], &a[child + 1]) {
                child += 1; // the bigger child
            }
        }
        if tr.on { tr.cmp(root, child); }
        st.cmps += 1;
        if !less(&a[root], &a[child]) {
            break; // parent >= both children: heap property holds
        }
        a.swap(root, child);
        if tr.on { tr.swap(root, child); }
        st.swaps += 1;
        root = child;
    }
}

fn heapsort<T: Copy, F: Fn(&T, &T) -> bool>(a: &mut [T], less: &F, tr: &Tracer, st: &mut Stats) {
    let n = a.len();
    if tr.on { tr.note("build a max-heap"); }
    for root in (0..n / 2).rev() {
        sift_down(a, root, n, less, tr, st);
    }
    if tr.on { tr.note("pop the max to the end, n - 1 times"); }
    for end in (1..n).rev() {
        a.swap(0, end); // the max goes to its final slot
        if tr.on { tr.swap(0, end); tr.mark(end, "done"); }
        st.swaps += 1;
        sift_down(a, 0, end, less, tr, st);
    }
    if n > 0 && tr.on { tr.mark(0, "done"); }
}

fn insertion_sort<T: Copy, F: Fn(&T, &T) -> bool>(a: &mut [T], less: &F, st: &mut Stats) {
    for i in 1..a.len() {
        let mut j = i;
        while j > 0 {
            st.cmps += 1;
            if !less(&a[j], &a[j - 1]) {
                break;
            }
            a.swap(j - 1, j);
            st.swaps += 1;
            j -= 1;
        }
    }
}

/// Introsort: quicksort, but after `limit` levels hand the range to heapsort;
/// ranges of 16 or fewer elements are left to one insertion sort pass.
fn introsort<T: Copy, F: Fn(&T, &T) -> bool>(a: &mut [T], rule: Pivot, less: &F, st: &mut Stats) {
    let n = a.len();
    let limit = 2 * (usize::BITS - n.leading_zeros()); // about 2 log2(n)
    intro_rec(a, 0, n, limit, rule, less, st, 0);
    insertion_sort(a, less, st); // every element is within its small range
}

fn intro_rec<T: Copy, F: Fn(&T, &T) -> bool>(
    a: &mut [T], lo: usize, hi: usize, limit: u32, rule: Pivot, less: &F, st: &mut Stats, depth: u32,
) {
    st.depth = st.depth.max(depth);
    if hi - lo <= 16 {
        return;
    }
    if limit == 0 {
        st.fallbacks += 1;
        heapsort(&mut a[lo..hi], less, &Tracer::off(), st);
        return;
    }
    let off = Tracer::off();
    choose_pivot(a, lo, hi, rule, less, &off, st);
    let m = partition(a, lo, hi, less, &off, st);
    intro_rec(a, lo, m, limit - 1, rule, less, st, depth + 1);
    intro_rec(a, m + 1, hi, limit - 1, rule, less, st, depth + 1);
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
    fn vec(&mut self, n: usize) -> Vec<i64> {
        (0..n).map(|_| (self.next() % 1_000_000) as i64).collect()
    }
}

fn input(kind: &str, n: usize) -> Vec<i64> {
    let mut v = Rng(42).vec(n);
    match kind {
        "sorted" => v.sort(),
        "reversed" => {
            v.sort();
            v.reverse()
        }
        "equal" => v.iter_mut().for_each(|x| *x = 7),
        _ => {}
    }
    v
}

fn std_unstable_count(v: &mut [i64]) -> u64 {
    let mut c = 0u64;
    v.sort_unstable_by(|x, y| {
        c += 1;
        x.cmp(y)
    });
    c
}

const EXAMPLE: [i64; 8] = [5, 2, 9, 1, 7, 3, 8, 6];
const LT: fn(&i64, &i64) -> bool = |x, y| x < y;

fn main() {
    let mode = std::env::args().nth(1).unwrap_or_default();
    let tr = Tracer::new();
    match mode.as_str() {
        "quick" | "med3" | "heap" => {
            let given: Vec<i64> = std::env::args().skip(2).map(|v| v.parse().expect("a number")).collect();
            let mut a: Vec<i64> = if given.is_empty() { EXAMPLE.to_vec() } else { given };
            println!("input:  {:?}", a);
            let mut st = Stats::default();
            let n = a.len();
            match mode.as_str() {
                "quick" => quicksort(&mut a, 0, n, Pivot::Last, &LT, &tr, &mut st, 0),
                "med3" => quicksort(&mut a, 0, n, Pivot::Med3, &LT, &tr, &mut st, 0),
                _ => heapsort(&mut a, &LT, &tr, &mut st),
            }
            println!("output: {:?}", a);
            if mode == "heap" {
                println!("{} comparisons, {} swaps", st.cmps, st.swaps);
            } else {
                println!("{} comparisons, {} swaps, recursion depth {}", st.cmps, st.swaps, st.depth);
            }
        }
        "count" => {
            let n = 10_000;
            println!("n = {n}: comparisons (and max recursion depth)");
            println!("{:>9} {:>20} {:>18} {:>10}", "input", "quick, last pivot", "quick, median-3", "heapsort");
            for kind in ["random", "sorted", "reversed", "equal"] {
                let base = input(kind, n);
                let (mut a, mut sa) = (base.clone(), Stats::default());
                quicksort(&mut a, 0, n, Pivot::Last, &LT, &Tracer::off(), &mut sa, 0);
                let (mut b, mut sb) = (base.clone(), Stats::default());
                quicksort(&mut b, 0, n, Pivot::Med3, &LT, &Tracer::off(), &mut sb, 0);
                let (mut c, mut sc) = (base.clone(), Stats::default());
                heapsort(&mut c, &LT, &Tracer::off(), &mut sc);
                assert!(a == b && b == c && a.windows(2).all(|w| w[0] <= w[1]));
                println!("{:>9} {:>20} {:>18} {:>10}", kind,
                         format!("{} ({})", sa.cmps, sa.depth), format!("{} ({})", sb.cmps, sb.depth), sc.cmps);
            }
            println!();
            println!("{:>9} {:>22} {:>12} {:>14}", "input", "introsort, last pivot", "heap calls", "sort_unstable");
            for kind in ["random", "sorted", "reversed", "equal"] {
                let base = input(kind, n);
                let (mut a, mut sa) = (base.clone(), Stats::default());
                introsort(&mut a, Pivot::Last, &LT, &mut sa);
                let mut d = base.clone();
                let sd = std_unstable_count(&mut d);
                assert!(a == d);
                println!("{:>9} {:>22} {:>12} {:>14}", kind, format!("{} ({})", sa.cmps, sa.depth), sa.fallbacks, sd);
            }
        }
        "stable" => {
            // (key, letter): sort by key only; the letters show the input order
            let recs: Vec<(u8, char)> = vec![(2, 'a'), (1, 'b'), (2, 'c'), (0, 'd'), (1, 'e'), (2, 'f'), (0, 'g'), (1, 'h')];
            let show = |v: &[(u8, char)]| v.iter().map(|(k, c)| format!("{k}{c}")).collect::<Vec<_>>().join(" ");
            let by_key = |x: &(u8, char), y: &(u8, char)| x.0 < y.0;
            println!("input:     {}", show(&recs));
            let mut v = recs.clone();
            quicksort(&mut v, 0, 8, Pivot::Last, &by_key, &Tracer::off(), &mut Stats::default(), 0);
            println!("quicksort: {}", show(&v));
            let mut v = recs.clone();
            heapsort(&mut v, &by_key, &Tracer::off(), &mut Stats::default());
            println!("heapsort:  {}", show(&v));
        }
        "time" => {
            println!("{:>16} {:>11} {:>11} {:>11} {:>11} {:>13}", "input", "quick med3", "heapsort", "introsort", "std sort", "sort_unstable");
            for (n, kind) in [(100_000usize, "random"), (1_000_000, "random"), (1_000_000, "sorted"), (1_000_000, "equal")] {
                let base = input(kind, n);
                let ms = |t: Instant| format!("{:.1} ms", t.elapsed().as_secs_f64() * 1e3);
                let q = if kind == "equal" {
                    "(skipped)".to_string() // Lomuto on equal keys is quadratic
                } else {
                    let mut a = base.clone();
                    let t = Instant::now();
                    quicksort(&mut a, 0, n, Pivot::Med3, &LT, &Tracer::off(), &mut Stats::default(), 0);
                    ms(t)
                };
                let mut b = base.clone();
                let t = Instant::now();
                heapsort(&mut b, &LT, &Tracer::off(), &mut Stats::default());
                let h = ms(t);
                let mut c = base.clone();
                let t = Instant::now();
                introsort(&mut c, Pivot::Med3, &LT, &mut Stats::default());
                let i = ms(t);
                let mut d = base.clone();
                let t = Instant::now();
                d.sort();
                let s = ms(t);
                let mut e = base.clone();
                let t = Instant::now();
                e.sort_unstable();
                let u = ms(t);
                assert!(b == c && c == d && d == e);
                println!("{:>16} {:>11} {:>11} {:>11} {:>11} {:>13}", format!("{n} {kind}"), q, h, i, s, u);
            }
        }
        _ => eprintln!("usage: sort2 quick|med3|heap|count|stable|time"),
    }
}
```

---

## Quicksort on the example

Pivot = last element. Each partition puts its pivot in its final place; the trace goes to `out/quick.txt`.

```sh
./sort2 quick > out/quick.txt; grep -v TRACE out/quick.txt
```

```output
input:  [5, 2, 9, 1, 7, 3, 8, 6]
output: [1, 2, 3, 5, 6, 7, 8, 9]
14 comparisons, 8 swaps, recursion depth 3
```

- First partition around 6 gives `5 2 1 3 | 6 | 9 8 7`.
- 14 comparisons and 8 swaps; the recursion is only 3 levels deep.

---

## Sorted input: the bad pivot

The same 8 values, already sorted, with each pivot rule.

```sh
./sort2 quick 1 2 3 4 5 6 7 8 > out/quick_sorted.txt; grep -v TRACE out/quick_sorted.txt
./sort2 med3 1 2 3 4 5 6 7 8 > out/med3_sorted.txt; grep -v TRACE out/med3_sorted.txt
```

```output
input:  [1, 2, 3, 4, 5, 6, 7, 8]
output: [1, 2, 3, 4, 5, 6, 7, 8]
28 comparisons, 0 swaps, recursion depth 7
```

```output
input:  [1, 2, 3, 4, 5, 6, 7, 8]
output: [1, 2, 3, 4, 5, 6, 7, 8]
22 comparisons, 6 swaps, recursion depth 3
```

- Last element as pivot: it is always the maximum, so every split is n-1 : 0. 28 = 8*7/2 comparisons, depth 7.
- Median of first, middle and last keeps the splits balanced: depth 3.

---

## Heapsort on the example

Build a max-heap (sift down slots 3, 2, 1, 0), then swap the root to the end n-1 times.

```sh
./sort2 heap > out/heap.txt; grep -v TRACE out/heap.txt
```

```output
input:  [5, 2, 9, 1, 7, 3, 8, 6]
output: [1, 2, 3, 5, 6, 7, 8, 9]
26 comparisons, 18 swaps
```

- After the build phase the array is the heap `9 7 8 6 2 3 5 1`.
- More comparisons than quicksort's 14, but never more than about 2 n log2(n).

---

## Counting comparisons at n = 10000

```sh
./sort2 count | tee out/count.txt
```

```output
n = 10000: comparisons (and max recursion depth)
    input    quick, last pivot    quick, median-3   heapsort
   random          145792 (28)        144682 (23)     235406
   sorted      49722449 (9941)        125917 (13)     244487
 reversed      49874214 (9976)        224769 (30)     226671
    equal      49995000 (9999)    50024994 (9999)      29994

    input  introsort, last pivot   heap calls  sort_unstable
   random            155798 (21)            0         149916
   sorted            533293 (28)            1          10011
 reversed            515423 (28)            1          10011
```

- Last-element pivot on sorted or reversed input: about n^2/2 = 50 million comparisons and depth ~10000 (stack!).
- Equal keys break both pivot rules: Lomuto's strict `<` sends every equal key to one side.
- Heapsort is steady (226k-245k) and very cheap on equal keys.
- Introsort with the same bad pivot falls back to heapsort once (depth limit 28) and stays n log n.
- `sort_unstable` (pdqsort in Rust 1.75) needs only 10011 comparisons on sorted, reversed and all-equal input.

---

## Stability

Eight records sorted by their number only; the letter shows the input order.

```sh
./sort2 stable | tee out/stable.txt
```

```output
input:     2a 1b 2c 0d 1e 2f 0g 1h
quicksort: 0g 0d 1h 1b 1e 2c 2f 2a
heapsort:  0d 0g 1h 1e 1b 2f 2c 2a
```

- Neither sort keeps equal keys in input order (`0g` before `0d`, `1h 1e 1b`).
- Long-distance swaps are what make them in-place and fast. Use `sort` when you need stability.

---

## Timing against std

Run without traces. Measured on a small VPS; these timings vary noticeably from run to run, so compare ratios.

```sh
NO_TRACE=1 ./sort2 time | tee out/time.txt
```

```output
           input  quick med3    heapsort   introsort    std sort sort_unstable
   100000 random     25.8 ms     24.3 ms     17.1 ms     12.3 ms        7.1 ms
  1000000 random    214.7 ms    301.5 ms    207.7 ms    161.6 ms       62.7 ms
  1000000 sorted     94.2 ms    193.0 ms     96.5 ms      4.9 ms        3.9 ms
   1000000 equal   (skipped)     94.1 ms    402.5 ms      4.3 ms        5.3 ms
```

- Heapsort is slower than quicksort at the same O(n log n): its `i -> 2i` jumps miss the cache.
- `sort_unstable` is about 3x faster than our introsort on random input, and near-instant on sorted or all-equal input.
- Lomuto quicksort is skipped on equal keys (quadratic); our introsort survives them, but slowly.

---

## Cheat sheet

- Quicksort: partition around a pivot, recurse on both sides. O(n log n) on average, in place, O(n^2) worst case.
- Lomuto invariant: `a[lo..i) < pivot <= a[i..j)`; the pivot ends at `i`, its final place.
- Bad pivots: last element on sorted input; any strict-`<` partition on equal keys. Fix with median of three plus Hoare or three-way partitioning.
- Recursion depth is stack: unbalanced quicksort can overflow it.
- Heap: children of i at 2i+1 and 2i+2, parent >= children, max at slot 0.
- Heapsort: build the heap bottom-up, then swap the max to the end and sift down. O(n log n) always, in place, cache-unfriendly.
- Introsort: quicksort with a depth limit (about 2 log2 n), heapsort fallback, insertion sort for small ranges (libstdc++: 16).
- Rust 1.75 `sort_unstable` = pdqsort: insertion sort up to 20, heapsort after log2(n)+1 bad partitions, equal-key and pattern detection. None of these sorts is stable.

Next: **dsa08_binary_heaps**, binary heaps and priority queues.
