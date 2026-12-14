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
