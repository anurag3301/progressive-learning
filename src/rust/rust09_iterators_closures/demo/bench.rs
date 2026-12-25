// bench.rs: time the four functions of sums.rs, and one boxed version (rust09).
#[path = "sums.rs"]
mod sums;
use std::hint::black_box;
use std::time::Instant;

// the same chain behind dyn: one indirect call per item
fn sum_dyn(v: &[u32]) -> u32 {
    let it: Box<dyn Iterator<Item = u32> + '_> =
        Box::new(v.iter().filter(|x| *x % 2 == 0).map(|x| x.wrapping_mul(3)));
    let mut total = 0u32;
    for x in it {
        total = total.wrapping_add(x);
    }
    total
}

fn time(name: &str, n: usize, mut f: impl FnMut() -> u32) {
    let mut best = f64::MAX;
    let mut r = 0;
    for _ in 0..200 {
        let t = Instant::now();
        r = black_box(f());
        best = best.min(t.elapsed().as_nanos() as f64);
    }
    println!("{name:<10} {:>6.2} ns per item  (result {r})", best / n as f64);
}

fn main() {
    let n = 100_000usize;
    let v: Vec<u32> = (0..n as u32).map(|i| i.wrapping_mul(2654435761) >> 7).collect();
    let w: Vec<u32> = v.iter().rev().copied().collect();
    time("sum_loop", n, || sums::sum_loop(black_box(&v)));
    time("sum_chain", n, || sums::sum_chain(black_box(&v)));
    time("sum_dyn", n, || sum_dyn(black_box(&v)));
    time("dot_index", n, || sums::dot_index(black_box(&v), black_box(&w)));
    time("dot_zip", n, || sums::dot_zip(black_box(&v), black_box(&w)));
}
