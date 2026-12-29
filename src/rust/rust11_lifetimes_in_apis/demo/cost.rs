// rust11: what do the copies cost? Parse 200,000 lines both ways and count allocations.
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
use std::time::Instant;

struct Counting;
static ALLOCS: AtomicUsize = AtomicUsize::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, l: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Relaxed);
        System.alloc(l)
    }
    unsafe fn dealloc(&self, p: *mut u8, l: Layout) {
        System.dealloc(p, l)
    }
}

#[global_allocator]
static A: Counting = Counting;

fn pairs(text: &str) -> impl Iterator<Item = (&str, &str)> {
    text.lines().filter_map(|l| l.split_once('=')).map(|(k, v)| (k.trim(), v.trim()))
}

fn measure<T>(name: &str, parse: impl Fn() -> Vec<T>) {
    let before = ALLOCS.load(Relaxed);
    let n = parse().len();
    let allocs = ALLOCS.load(Relaxed) - before;
    let mut ms: Vec<f64> = (0..9)
        .map(|_| {
            let t = Instant::now();
            std::hint::black_box(parse());
            t.elapsed().as_secs_f64() * 1000.0
        })
        .collect();
    ms.sort_by(f64::total_cmp);
    println!("{name}: {n} settings, {allocs:6} allocations, {:5.1} ms", ms[4]);
}

fn main() {
    let text: String = (0..200_000).map(|i| format!("key{i} = value{i}\n")).collect();
    measure("borrowed", || pairs(&text).collect());
    measure("owned   ", || pairs(&text).map(|(k, v)| (k.to_string(), v.to_string())).collect());
}
