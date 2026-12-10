// dsa02: what the real std Vec does (rustc 1.75). A counting global allocator
// records every realloc: old and new size, whether the address changed, and how long
// it took. std only.
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
use std::time::Instant;

struct Counting;

static ALLOCS: AtomicUsize = AtomicUsize::new(0);
static N: AtomicUsize = AtomicUsize::new(0);
const MAX: usize = 64;
// realloc log: (old bytes, new bytes, moved, nanoseconds); written only by realloc
static mut LOG: [(usize, usize, bool, u128); MAX] = [(0, 0, false, 0); MAX];
static RECORD: AtomicUsize = AtomicUsize::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, l: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Relaxed);
        System.alloc(l)
    }
    unsafe fn dealloc(&self, p: *mut u8, l: Layout) {
        System.dealloc(p, l)
    }
    unsafe fn realloc(&self, p: *mut u8, l: Layout, new: usize) -> *mut u8 {
        let t = Instant::now();
        let q = System.realloc(p, l, new);
        let ns = t.elapsed().as_nanos();
        if RECORD.load(Relaxed) == 1 {
            let k = N.fetch_add(1, Relaxed);
            if k < MAX {
                LOG[k] = (l.size(), new, q != p, ns);
            }
        }
        q
    }
}

#[global_allocator]
static A: Counting = Counting;

fn first_caps<T>(name: &str, make: impl Fn() -> T) {
    let mut v: Vec<T> = Vec::new();
    let mut caps = vec![v.capacity()];
    for _ in 0..20 {
        v.push(make());
        if *caps.last().unwrap() != v.capacity() {
            caps.push(v.capacity());
        }
    }
    println!("{:<14} size {:>4}: capacity {:?}", name, std::mem::size_of::<T>(), caps);
}

fn main() {
    println!("--- capacities while pushing 20 elements");
    first_caps("Vec<u8>", || 0u8);
    first_caps("Vec<u32>", || 0u32);
    first_caps("Vec<[u8;2048]>", || [0u8; 2048]);

    println!("--- reserve, reserve_exact, with_capacity, shrink_to_fit, collect");
    let mut a: Vec<u32> = vec![1, 2, 3, 4];
    let mut b = a.clone();
    a.reserve(1);
    b.reserve_exact(1);
    println!("len 4 cap 4: reserve(1) -> cap {}   reserve_exact(1) -> cap {}", a.capacity(), b.capacity());
    let before = ALLOCS.load(Relaxed);
    let mut c: Vec<u32> = Vec::with_capacity(1000);
    for i in 0..1000 { c.push(i); }
    println!("with_capacity(1000) + 1000 pushes: {} allocation(s), cap {}", ALLOCS.load(Relaxed) - before, c.capacity());
    let mut d: Vec<u32> = Vec::new();
    for i in 0..1000 { d.push(i); }
    println!("1000 pushes from empty: cap {}", d.capacity());
    d.shrink_to_fit();
    println!("after shrink_to_fit:    cap {}", d.capacity());
    let e: Vec<u32> = (0..1000).collect();
    println!("(0..1000).collect():    cap {}", e.capacity());

    println!("--- every realloc while pushing 10 million u32");
    RECORD.store(1, Relaxed);
    let t = Instant::now();
    let mut v: Vec<u32> = Vec::new();
    for i in 0..10_000_000u32 { v.push(i); }
    let total = t.elapsed();
    RECORD.store(0, Relaxed);
    let n = N.load(Relaxed).min(MAX);
    let mut moved = 0;
    for k in 0..n {
        let (o, nw, m, ns) = unsafe { LOG[k] };
        if m { moved += 1; }
        if o >= 64 * 1024 {
            println!("{:>10} -> {:>10} bytes  {:<8} {:>9.1} us", o, nw, if m { "moved" } else { "in place" }, ns as f64 / 1000.0);
        }
    }
    println!("reallocs {}  moved {}  final cap {}  total {:.1} ms", n, moved, v.capacity(), total.as_secs_f64() * 1e3);
}
