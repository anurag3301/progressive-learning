<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` (no Cargo, no crates; these outputs are from **rustc 1.75** on Ubuntu 24.04).

```sh
rustc --version
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

`search.rs` includes a small shared tracer with `#[path = "../../_common/trace.rs"]`, so keep this layout:

```sh
mkdir -p course/_common course/dsa01/demo
cd course/dsa01/demo      # put trace.rs in course/_common, search.rs here
```

---

## The shared tracer

Every traced step prints one `TRACE {json}` line (the video's animations replay them). It is silent when `NO_TRACE` is set.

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

## Three ways to answer "is x in the set?"

Linear search, binary search (both counting comparisons) and `HashSet`, plus the counting and timing harness. One program, five modes.

```rust search.rs
//! dsa01: three ways to answer "is x in the set?", traced and timed.
//!   ./search trace linear 71    one traced linear search on 16 sorted values
//!   ./search trace binary 71    the same with binary search
//!   ./search count              average comparisons per lookup as n grows
//!   NO_TRACE=1 ./search bench   ns per lookup: linear, binary, slice::binary_search, HashSet
//!   NO_TRACE=1 ./search build   cost of building each structure for n = 1M
#[path = "../../_common/trace.rs"]
mod trace;

use std::collections::HashSet;
use std::hint::black_box;
use std::time::Instant;
use trace::Tracer;

/// trace only when tracing is on (Tracer formats its line before checking `on`)
macro_rules! t {
    ($tr:expr, $($call:tt)*) => { if $tr.on { $tr.$($call)*; } };
}

const DEMO: [u64; 16] = [3, 7, 12, 18, 21, 26, 31, 35, 42, 47, 53, 58, 64, 71, 77, 85];

/// O(n): look at every element until we find x. Works on unsorted data too.
fn linear_search(v: &[u64], x: u64, tr: &Tracer, cmps: &mut u64) -> Option<usize> {
    for i in 0..v.len() {
        t!(tr, ptr("i", i));
        t!(tr, look(i));
        *cmps += 1;
        if v[i] == x {
            t!(tr, mark(i, "done"));
            return Some(i);
        }
        t!(tr, mark(i, "dim"));
    }
    None
}

/// O(log n): v must be sorted. Invariant: if x is in v, it is in v[lo..hi].
fn binary_search(v: &[u64], x: u64, tr: &Tracer, cmps: &mut u64) -> Option<usize> {
    let (mut lo, mut hi) = (0, v.len());
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        t!(tr, ptr("mid", mid));
        t!(tr, look(mid));
        *cmps += 1;
        if v[mid] == x {
            t!(tr, mark(mid, "done"));
            return Some(mid);
        }
        if v[mid] < x {
            dim(tr, lo, mid + 1);
            lo = mid + 1;
            if lo < v.len() {
                t!(tr, ptr("lo", lo));
            }
        } else {
            dim(tr, mid, hi);
            hi = mid;
            if hi > 0 {
                t!(tr, ptr("last", hi - 1)); // last candidate slot, hi itself is exclusive
            }
        }
    }
    None
}

/// trace only: grey out slots a..b, which can no longer hold x
fn dim(tr: &Tracer, a: usize, b: usize) {
    if tr.on {
        for k in a..b {
            tr.mark(k, "dim");
        }
    }
}

struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        // xorshift64*: fast, deterministic, good enough for benchmark inputs
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        self.0.wrapping_mul(0x2545F4914F6CDD1D)
    }
}

/// best of 3 runs, in ns per lookup
fn time_per_lookup<F: FnMut(u64) -> bool>(queries: &[u64], mut f: F) -> f64 {
    let mut best = f64::MAX;
    for _ in 0..3 {
        let t = Instant::now();
        let mut hits = 0u64;
        for &q in queries {
            hits += f(black_box(q)) as u64;
        }
        black_box(hits);
        best = best.min(t.elapsed().as_nanos() as f64 / queries.len() as f64);
    }
    best
}

const SIZES: [usize; 9] = [16, 64, 256, 1024, 4096, 16384, 65536, 262144, 1048576];

fn main() {
    let args: Vec<String> = std::env::args().collect();
    match args.get(1).map(String::as_str) {
        Some("trace") => {
            let tr = Tracer::new();
            let x: u64 = args[3].parse().unwrap();
            let mut c = 0;
            println!("values {:?}, looking for {}", DEMO, x);
            let r = if args[2] == "linear" {
                linear_search(&DEMO, x, &tr, &mut c)
            } else {
                binary_search(&DEMO, x, &tr, &mut c)
            };
            println!("{} search for {}: {:?} after {} comparisons", args[2], x, r, c);
        }
        Some("count") => {
            let off = Tracer::off();
            println!("{:>8} {:>12} {:>12} {:>8}", "n", "linear avg", "binary avg", "log2(n)");
            for &n in &SIZES {
                let v: Vec<u64> = (0..n as u64).map(|i| 2 * i).collect();
                let mut rng = Rng(42);
                let q = 2000;
                let (mut cl, mut cb) = (0u64, 0u64);
                for _ in 0..q {
                    let x = rng.next() % (2 * n as u64); // about half are hits (even keys)
                    linear_search(&v, x, &off, &mut cl);
                    binary_search(&v, x, &off, &mut cb);
                }
                println!("{:>8} {:>12.1} {:>12.1} {:>8.0}", n, cl as f64 / q as f64,
                         cb as f64 / q as f64, (n as f64).log2());
            }
        }
        Some("bench") => {
            let off = Tracer::off();
            println!("ns per lookup (best of 3), about half the keys present");
            println!("{:>8} {:>10} {:>10} {:>10} {:>10}", "n", "linear", "binary", "std bsearch", "HashSet");
            for &n in &SIZES {
                let v: Vec<u64> = (0..n as u64).map(|i| 2 * i).collect();
                let set: HashSet<u64> = v.iter().copied().collect();
                let mut rng = Rng(7);
                let queries: Vec<u64> = (0..200_000).map(|_| rng.next() % (2 * n as u64)).collect();
                let nl = (100_000_000 / n).clamp(200, 200_000); // keep linear search affordable
                let mut c = 0;
                let lin = time_per_lookup(&queries[..nl], |x| linear_search(&v, x, &off, &mut c).is_some());
                let bin = time_per_lookup(&queries, |x| binary_search(&v, x, &off, &mut c).is_some());
                let stdb = time_per_lookup(&queries, |x| v.binary_search(&x).is_ok());
                let hs = time_per_lookup(&queries, |x| set.contains(&x));
                println!("{:>8} {:>10.1} {:>10.1} {:>10.1} {:>10.1}", n, lin, bin, stdb, hs);
            }
        }
        Some("build") => {
            let n = 1usize << 20;
            let mut rng = Rng(3);
            let data: Vec<u64> = (0..n).map(|_| rng.next()).collect();
            let t = Instant::now();
            let mut v = data.clone();
            v.sort_unstable();
            println!("sorted Vec, 1M keys:            {:>6.1} ms", t.elapsed().as_secs_f64() * 1e3);
            black_box(&v);
            let t = Instant::now();
            let mut s: HashSet<u64> = HashSet::new();
            for &x in &data {
                s.insert(x);
            }
            println!("HashSet, 1M inserts:            {:>6.1} ms", t.elapsed().as_secs_f64() * 1e3);
            black_box(&s);
            let t = Instant::now();
            let mut s2: HashSet<u64> = HashSet::with_capacity(n);
            for &x in &data {
                s2.insert(x);
            }
            println!("HashSet::with_capacity, 1M:     {:>6.1} ms", t.elapsed().as_secs_f64() * 1e3);
            black_box(&s2);
            println!("Vec: {} MiB of keys; HashSet capacity after growing: {}",
                     n * 8 >> 20, s.capacity());
        }
        _ => eprintln!("usage: search trace linear|binary X | count | bench | build"),
    }
}
```

---

## Linear vs binary, on 16 sorted values

```sh
mkdir -p out
rustc -O --edition 2021 search.rs -o search
./search trace linear 71 > out/linear.txt
./search trace binary 71 > out/binary.txt
./search trace binary 50 > out/binary_miss.txt
tail -1 out/linear.txt
tail -1 out/binary.txt
tail -1 out/binary_miss.txt
```

```output
linear search for 71: Some(13) after 14 comparisons
binary search for 71: Some(13) after 4 comparisons
binary search for 50: None after 4 comparisons
```

- linear search walks slot by slot: 71 is in slot 13, so **14 comparisons**
- binary search halves the range each time (16, 7, 3, 1): **4 comparisons**
- a missing key (50) also takes only 4; the traces before each summary line are in `out/*.txt`

---

## Counting comparisons as n grows

```sh
./search count | tee out/count.txt
```

```output
       n   linear avg   binary avg  log2(n)
      16         12.2          3.7        4
      64         48.1          5.6        6
     256        193.1          7.5        8
    1024        765.7          9.5       10
    4096       3046.2         11.5       12
   16384      12426.0         13.5       14
   65536      49281.8         15.5       16
  262144     196115.3         17.5       18
 1048576     783842.1         19.5       20
```

- binary search follows `log2(n)` almost exactly: 19.5 comparisons at a million keys
- linear search needs about ¾·n, because about half the keys looked up are missing (a full scan)
- O(n) vs O(log n): 783 842 vs 19.5 at n = 1 048 576

---

## Measuring real time

```sh
NO_TRACE=1 ./search bench | tee out/bench.txt
```

```output
ns per lookup (best of 3), about half the keys present
       n     linear     binary std bsearch    HashSet
      16        8.8       20.0       16.0       11.0
      64       22.0       29.0       23.0       11.4
     256       89.5       39.0       30.7       11.3
    1024      368.1       48.4       37.8       11.6
    4096     1390.2       59.0       47.3       12.0
   16384     5515.5       75.4       61.3       12.4
   65536    21391.3       94.3       76.5       14.6
  262144    90890.0      124.3      105.3       21.5
 1048576   514574.3      300.5      202.1       62.8
```

(One run under WSL2 on Ubuntu 24.04; your numbers will differ, the shape should not.)

- at **16 keys, linear search is fastest** (8.8 ns): simple loop, predictable branch
- linear grows with n: half a millisecond per lookup at a million keys
- binary grows slowly; the standard library's `binary_search` beats ours at every size
- `HashSet` stays flat around 11–12 ns until the table outgrows the caches; at a million keys it is about 8000× faster than linear

---

## Building costs time too

```sh
NO_TRACE=1 ./search build | tee out/build.txt
```

```output
sorted Vec, 1M keys:              30.8 ms
HashSet, 1M inserts:              94.6 ms
HashSet::with_capacity, 1M:       61.7 ms
Vec: 8 MiB of keys; HashSet capacity after growing: 1835008
```

- sorting 1M keys is cheaper than inserting them into a `HashSet`
- `HashSet::with_capacity` avoids the regrowth and rehashing, and is much faster than growing from empty
- if you only look up a few times, building the structure may cost more than a plain scan

---

## Cheat sheet

- **Big O** describes how cost grows with n, ignoring constants and small inputs
- linear search: O(n), works on unsorted data; binary search: O(log n), needs sorted data
- `HashSet` lookup: expected O(1), worst case O(n); costs a hash per lookup and extra memory
- count steps to choose an approach, **measure** to confirm it
- measure with `rustc -O`, many repetitions, `std::hint::black_box`, best of several runs, fixed-seed inputs
- constants, caches and branch prediction decide real cost: at small n the "worse" algorithm can win
- include the build cost (sorting, hashing) when comparing

Next: **dsa02**, dynamic arrays.
