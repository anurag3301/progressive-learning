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
