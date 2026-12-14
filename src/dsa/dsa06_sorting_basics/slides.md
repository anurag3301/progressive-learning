<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` (std only, no Cargo). These outputs come from **rustc 1.75** on a small VPS (Ubuntu 24.04, 2 vCPU Xeon E5-2680 v4).

The demo includes the shared tracer `src/dsa/_common/trace.rs` (one `TRACE {json}` line per step; `NO_TRACE=1` silences it). Keep the repo layout so the `#[path]` in `sort.rs` finds it.

```sh
rustc --version
mkdir -p out
rustc -O --edition 2021 sort.rs -o sort
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

---

## sort.rs: both sorts, traced and counted

Insertion sort keeps a sorted prefix; merge sort splits, recurses and merges through a buffer (traced as slots n..2n-1). Every trace call is guarded by `if tr.on` so timing runs pay nothing for it.

```rust sort.rs
//! dsa06: insertion sort and merge sort, from scratch, with traces.
//!
//!   ./sort ins [v..]    trace insertion sort on the 8-value example (or on v..)
//!   ./sort merge [v..]  trace merge sort (slots n..2n-1 of the trace = the buffer)
//!   ./sort stable   equal keys: which sorts keep their original order?
//!   ./sort count    comparisons and moves as n grows, vs std's sort
//!   ./sort time     wall-clock times (run with NO_TRACE=1)
//!
//! Every trace call is guarded with `if tr.on`: Tracer formats its message
//! before checking whether it is on, so unguarded calls would cost an
//! allocation per step even in timing runs.
#[path = "../../_common/trace.rs"]
mod trace;
use std::fmt::Display;
use std::time::Instant;
use trace::Tracer;

#[derive(Default)]
struct Stats {
    cmps: u64,
    moves: u64,
}

/// Insertion sort. Invariant: before step i, a[..i] is sorted.
fn insertion_sort<T: Copy, F: Fn(&T, &T) -> bool>(a: &mut [T], less: F, tr: &Tracer, st: &mut Stats) {
    for i in 1..a.len() {
        if tr.on { tr.ptr("i", i); }
        let mut j = i;
        while j > 0 {
            if tr.on { tr.cmp(j - 1, j); }
            st.cmps += 1;
            if !less(&a[j], &a[j - 1]) {
                break; // a[j-1] <= a[j]: in place (equal keys stop here: stable)
            }
            a.swap(j - 1, j);
            if tr.on { tr.swap(j - 1, j); }
            st.moves += 1;
            j -= 1;
        }
    }
    if tr.on {
        for k in 0..a.len() {
            tr.mark(k, "done");
        }
    }
}

/// Merge sort, top-down. The buffer is traced as slots n..2n.
fn merge_sort<T: Copy + Display, F: Fn(&T, &T) -> bool>(a: &mut [T], less: F, tr: &Tracer, st: &mut Stats) {
    let mut buf = a.to_vec();
    sort_rec(a, &mut buf, 0, a.len(), &less, tr, st);
    if tr.on {
        for k in 0..a.len() {
            tr.mark(k, "done");
        }
    }
}

fn sort_rec<T: Copy + Display, F: Fn(&T, &T) -> bool>(
    a: &mut [T], buf: &mut [T], lo: usize, hi: usize, less: &F, tr: &Tracer, st: &mut Stats,
) {
    if hi - lo < 2 {
        return; // 0 or 1 element: already sorted
    }
    let mid = lo + (hi - lo) / 2;
    sort_rec(a, buf, lo, mid, less, tr, st);
    sort_rec(a, buf, mid, hi, less, tr, st);
    merge(a, buf, lo, mid, hi, less, tr, st);
}

/// Merge the sorted runs a[lo..mid] and a[mid..hi] through the buffer.
fn merge<T: Copy + Display, F: Fn(&T, &T) -> bool>(
    a: &mut [T], buf: &mut [T], lo: usize, mid: usize, hi: usize, less: &F, tr: &Tracer, st: &mut Stats,
) {
    let n = a.len();
    if tr.on { tr.note(&format!("merge [{}..{}) with [{}..{})", lo, mid, mid, hi)); }
    for k in lo..hi {
        buf[k] = a[k];
        if tr.on { tr.set(n + k, buf[k]); }
        st.moves += 1;
    }
    let (mut i, mut j) = (lo, mid);
    for k in lo..hi {
        let take_left = if i == mid {
            false
        } else if j == hi {
            true
        } else {
            if tr.on { tr.cmp(n + i, n + j); }
            st.cmps += 1;
            !less(&buf[j], &buf[i]) // on a tie take the left one: stable
        };
        let v = if take_left {
            i += 1;
            buf[i - 1]
        } else {
            j += 1;
            buf[j - 1]
        };
        a[k] = v;
        if tr.on { tr.set(k, v); }
        st.moves += 1;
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
    fn vec(&mut self, n: usize) -> Vec<i64> {
        (0..n).map(|_| (self.next() % 1_000_000) as i64).collect()
    }
}

const EXAMPLE: [i64; 8] = [5, 2, 9, 1, 7, 3, 8, 6];

fn std_count(v: &mut [i64]) -> u64 {
    let mut c = 0u64;
    v.sort_by(|x, y| {
        c += 1;
        x.cmp(y)
    });
    c
}

fn main() {
    let mode = std::env::args().nth(1).unwrap_or_default();
    let tr = Tracer::new();
    match mode.as_str() {
        "ins" | "merge" => {
            // the 8-value example, or the values given after the mode
            let given: Vec<i64> = std::env::args().skip(2).map(|v| v.parse().expect("a number")).collect();
            let input: Vec<i64> = if given.is_empty() { EXAMPLE.to_vec() } else { given };
            let mut a = input.clone();
            println!("input:  {:?}", a);
            let mut st = Stats::default();
            if mode == "ins" {
                insertion_sort(&mut a, |x, y| x < y, &tr, &mut st);
            } else {
                merge_sort(&mut a, |x, y| x < y, &tr, &mut st);
            }
            println!("output: {:?}", a);
            println!("{} comparisons, {} {}", st.cmps, st.moves, if mode == "ins" { "swaps" } else { "writes (copy to buffer + merge back)" });
            let mut s = input.clone();
            println!("std sort_by on the same {} values: {} comparisons", s.len(), std_count(&mut s));
        }
        "stable" => {
            let off = Tracer::off();
            // (key, original position): sort by key only
            let recs: Vec<(u8, char)> = vec![(2, 'a'), (1, 'b'), (2, 'c'), (0, 'd'), (1, 'e'), (2, 'f'), (0, 'g'), (1, 'h')];
            let show = |v: &[(u8, char)]| v.iter().map(|(k, c)| format!("{k}{c}")).collect::<Vec<_>>().join(" ");
            println!("input:          {}", show(&recs));
            let mut v = recs.clone();
            insertion_sort(&mut v, |x, y| x.0 < y.0, &off, &mut Stats::default());
            println!("insertion sort: {}", show(&v));
            let mut v = recs.clone();
            merge_sort_pairs(&mut v, &off);
            println!("merge sort:     {}", show(&v));
            // a larger input: do equal keys keep their input order?
            let mut rng = Rng(7);
            let big: Vec<(u8, u32)> = (0..10_000).map(|i| ((rng.next() % 10) as u8, i)).collect();
            let kept = |v: &[(u8, u32)]| v.windows(2).all(|w| w[0].0 != w[1].0 || w[0].1 < w[1].1);
            let mut v = big.clone();
            insertion_sort(&mut v, |x, y| x.0 < y.0, &off, &mut Stats::default());
            println!("10000 records, 10 keys: insertion sort keeps order of equals: {}", kept(&v));
            let mut v = big.clone();
            merge_sort_u32(&mut v, &off);
            println!("10000 records, 10 keys: merge sort keeps order of equals:     {}", kept(&v));
            let mut v = big.clone();
            v.sort_by_key(|r| r.0);
            println!("10000 records, 10 keys: std sort_by_key keeps order:          {}", kept(&v));
            let mut v = big.clone();
            v.sort_unstable_by_key(|r| r.0);
            println!("10000 records, 10 keys: std sort_unstable_by_key keeps order: {}", kept(&v));
        }
        "count" => {
            let off = Tracer::off();
            println!("{:>7} {:>8} {:>14} {:>12} {:>12} {:>12}", "n", "input", "insertion cmp", "merge cmp", "std cmp", "n*log2(n)");
            for &(n, kind) in &[(8, "random"), (100, "random"), (1000, "random"), (10_000, "random"),
                                (1000, "sorted"), (1000, "reversed")] {
                let mut base = Rng(42).vec(n);
                if kind == "sorted" { base.sort(); }
                if kind == "reversed" { base.sort(); base.reverse(); }
                let mut a = base.clone();
                let mut si = Stats::default();
                insertion_sort(&mut a, |x, y| x < y, &off, &mut si);
                let mut b = base.clone();
                let mut sm = Stats::default();
                merge_sort(&mut b, |x, y| x < y, &off, &mut sm);
                let mut c = base.clone();
                let sc = std_count(&mut c);
                assert!(a == b && b == c);
                println!("{:>7} {:>8} {:>14} {:>12} {:>12} {:>12.0}", n, kind, si.cmps, sm.cmps, sc, n as f64 * (n as f64).log2());
            }
        }
        "time" => {
            let off = Tracer::off();
            println!("{:>9} {:>12} {:>12} {:>12} {:>14}", "n", "insertion", "merge", "std sort", "sort_unstable");
            for &n in &[1_000usize, 10_000, 50_000, 1_000_000] {
                let base = Rng(42).vec(n);
                let ms = |t: Instant| format!("{:.2} ms", t.elapsed().as_secs_f64() * 1e3);
                let ins = if n <= 50_000 {
                    let mut a = base.clone();
                    let t = Instant::now();
                    insertion_sort(&mut a, |x, y| x < y, &off, &mut Stats::default());
                    ms(t)
                } else {
                    "(skipped)".to_string()
                };
                let mut b = base.clone();
                let t = Instant::now();
                merge_sort(&mut b, |x, y| x < y, &off, &mut Stats::default());
                let mer = ms(t);
                let mut c = base.clone();
                let t = Instant::now();
                c.sort();
                let st = ms(t);
                let mut d = base.clone();
                let t = Instant::now();
                d.sort_unstable();
                let un = ms(t);
                assert!(b == c && c == d);
                println!("{:>9} {:>12} {:>12} {:>12} {:>14}", n, ins, mer, st, un);
            }
        }
        _ => eprintln!("usage: sort ins|merge|stable|count|time"),
    }
}

// merge_sort needs Display for the trace; records get thin wrappers.
fn merge_sort_pairs(v: &mut Vec<(u8, char)>, tr: &Tracer) {
    let mut w: Vec<Rec<char>> = v.iter().map(|&(k, c)| Rec(k, c)).collect();
    merge_sort(&mut w, |x, y| x.0 < y.0, tr, &mut Stats::default());
    *v = w.iter().map(|r| (r.0, r.1)).collect();
}

fn merge_sort_u32(v: &mut Vec<(u8, u32)>, tr: &Tracer) {
    let mut w: Vec<Rec<u32>> = v.iter().map(|&(k, c)| Rec(k, c)).collect();
    merge_sort(&mut w, |x, y| x.0 < y.0, tr, &mut Stats::default());
    *v = w.iter().map(|r| (r.0, r.1)).collect();
}

#[derive(Clone, Copy)]
struct Rec<T>(u8, T);
impl<T: Display> Display for Rec<T> {
    fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        write!(f, "{}", self.0)
    }
}
```

---

## Insertion sort on the example

```sh
./sort ins > out/ins.txt; grep -v TRACE out/ins.txt
```

```output
input:  [5, 2, 9, 1, 7, 3, 8, 6]
output: [1, 2, 3, 5, 6, 7, 8, 9]
17 comparisons, 12 swaps
std sort_by on the same 8 values: 17 comparisons
```

- 12 swaps = the 12 inversions of the input (pairs in the wrong order).
- std's `sort_by` made the same 17 comparisons: for short slices it uses insertion sort.
- `out/ins.txt` also holds the `TRACE` lines the video replays.

---

## Best and worst inputs

```sh
./sort ins 8 7 6 5 4 3 2 1 > out/ins_rev.txt; grep -v TRACE out/ins_rev.txt
./sort ins 1 2 3 5 4 6 7 8 > out/ins_near.txt; grep -v TRACE out/ins_near.txt
```

```output
input:  [8, 7, 6, 5, 4, 3, 2, 1]
output: [1, 2, 3, 4, 5, 6, 7, 8]
28 comparisons, 28 swaps
std sort_by on the same 8 values: 28 comparisons
```

```output
input:  [1, 2, 3, 5, 4, 6, 7, 8]
output: [1, 2, 3, 4, 5, 6, 7, 8]
8 comparisons, 1 swaps
std sort_by on the same 8 values: 8 comparisons
```

- Reversed: every pair is an inversion, n(n-1)/2 = 28.
- Nearly sorted: one swap, n comparisons.

---

## Merge sort on the example

```sh
./sort merge > out/merge.txt; grep -v TRACE out/merge.txt
```

```output
input:  [5, 2, 9, 1, 7, 3, 8, 6]
output: [1, 2, 3, 5, 6, 7, 8, 9]
17 comparisons, 48 writes (copy to buffer + merge back)
std sort_by on the same 8 values: 17 comparisons
```

- Same 17 comparisons here, but 48 writes: each of the 3 levels copies 8 values into the buffer and 8 back.

---

## Both sorts on 12 values

```sh
./sort ins 12 3 10 1 8 5 11 2 9 6 4 7 > out/ins12.txt; grep -v TRACE out/ins12.txt
./sort merge 12 3 10 1 8 5 11 2 9 6 4 7 > out/merge12.txt; grep -v TRACE out/merge12.txt
grep -c '"op":"cmp"' out/ins.txt out/merge.txt out/ins12.txt out/merge12.txt
```

```output
input:  [12, 3, 10, 1, 8, 5, 11, 2, 9, 6, 4, 7]
output: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
46 comparisons, 37 swaps
std sort_by on the same 12 values: 46 comparisons
```

```output
input:  [12, 3, 10, 1, 8, 5, 11, 2, 9, 6, 4, 7]
output: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
30 comparisons, 88 writes (copy to buffer + merge back)
std sort_by on the same 12 values: 46 comparisons
```

```output
out/ins.txt:17
out/merge.txt:17
out/ins12.txt:46
out/merge12.txt:30
```

- Merge sort compares less (30 vs 46) but moves much more data (88 writes vs 37 swaps).
- The trace files hold exactly as many compare steps as the programs counted.

---

## Stability

```sh
./sort stable | tee out/stable.txt
```

```output
input:          2a 1b 2c 0d 1e 2f 0g 1h
insertion sort: 0d 0g 1b 1e 1h 2a 2c 2f
merge sort:     0d 0g 1b 1e 1h 2a 2c 2f
10000 records, 10 keys: insertion sort keeps order of equals: true
10000 records, 10 keys: merge sort keeps order of equals:     true
10000 records, 10 keys: std sort_by_key keeps order:          true
10000 records, 10 keys: std sort_unstable_by_key keeps order: false
```

- Records are sorted by the number only; the letter shows the input order.
- Insertion sort stops at an equal key; merge takes the left element on a tie: both stable.
- `sort_unstable_by_key` reordered equal keys, as its name warns.

---

## Counting comparisons

```sh
./sort count | tee out/count.txt
```

```output
      n    input  insertion cmp    merge cmp      std cmp    n*log2(n)
      8   random             24           15           24           24
    100   random           2418          546          659          664
   1000   random         252393         8699         9751         9966
  10000   random       25055518       120375       128163       132877
   1000   sorted            999         4932          999         9966
   1000 reversed         499500         5044         1861         9966
```

- Insertion sort: n-1 on sorted input, n(n-1)/2 on reversed, about n^2/4 on random.
- Merge sort: below n log2 n, but 4932 even on sorted input.
- std: 999 on sorted and 1861 on reversed input (it finds runs); same as insertion sort at n = 8.

---

## Timing

```sh
NO_TRACE=1 ./sort time | tee out/time.txt
```

```output
        n    insertion        merge     std sort  sort_unstable
     1000      1.17 ms      0.13 ms      0.06 ms        0.05 ms
    10000     67.08 ms      1.85 ms      0.76 ms        0.37 ms
    50000   1456.56 ms      9.12 ms      3.96 ms        1.73 ms
  1000000    (skipped)    388.09 ms    188.25 ms       72.62 ms
```

- Measured on a small VPS; your numbers will differ, the shape will not.
- Insertion sort grows quadratically: 50,000 values took about 1.5 s.
- Rust 1.75's `sort` is an adaptive merge sort inspired by timsort (with insertion sort for short slices); `sort_unstable` is pattern-defeating quicksort.

---

## Cheat sheet

- Insertion sort: invariant `a[..i]` sorted; O(n^2), O(n) on sorted input; stable; in place.
- Its swaps = the inversions of the input.
- Merge sort: split, sort halves, merge; O(n log n) always; stable (ties take the left); O(n) buffer.
- Merge sort is not adaptive; std's run-detecting merge sort is.
- Stable = equal keys keep their order; needed for multi-key sorts.
- Rust: `sort`/`sort_by_key` stable; `sort_unstable*` faster, no order guarantee for equals.
- Real sorts are hybrids: insertion sort below about 20 elements.

Next: **dsa07_quicksort_heapsort**, partitioning, bad pivots, heapsort and introsort.
