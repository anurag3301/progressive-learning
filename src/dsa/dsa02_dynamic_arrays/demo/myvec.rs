// dsa02: a dynamic array from scratch (std only), with a trace of every write.
//   ./myvec trace   the animated run: 13 pushes, every grow and copy traced
//   ./myvec cost    the cost of each push, and copy counts for three growth policies
//   ./myvec time    timing at scale (NO_TRACE is implied), against std Vec
#[path = "../../_common/trace.rs"]
mod trace;
use trace::Tracer;

use std::alloc::{alloc, dealloc, handle_alloc_error, Layout};
use std::hint::black_box;
use std::ptr;
use std::time::Instant;

#[derive(Clone, Copy)]
enum Policy {
    Double,      // like std Vec: cap * 2 (minimum 4)
    Half,        // cap * 1.5
    Add(usize),  // cap + k: a constant step
}

fn next_cap(cap: usize, p: Policy) -> usize {
    match p {
        Policy::Double => (cap * 2).max(4),
        Policy::Half => (cap + cap / 2).max(4),
        Policy::Add(k) => cap + k,
    }
}

struct MyVec<T> {
    ptr: *mut T,
    len: usize,
    cap: usize,
    policy: Policy,
    copies: usize,   // elements moved to a new buffer
    grows: usize,
    tr: Tracer,
}

impl<T: Copy + std::fmt::Display> MyVec<T> {
    fn new(policy: Policy, tr: Tracer) -> Self {
        MyVec { ptr: ptr::null_mut(), len: 0, cap: 0, policy, copies: 0, grows: 0, tr }
    }

    fn grow(&mut self) {
        let new_cap = next_cap(self.cap, self.policy);
        let layout = Layout::array::<T>(new_cap).unwrap();
        let new_ptr = unsafe { alloc(layout) } as *mut T;     // 1. a bigger buffer
        if new_ptr.is_null() {
            handle_alloc_error(layout);
        }
        if self.tr.on {   // Tracer formats its line before checking, so guard it
            self.tr.note(&format!("full: grow {} -> {}", self.cap, new_cap));
        }
        for i in 0..self.len {                                 // 2. copy every element
            unsafe { ptr::write(new_ptr.add(i), ptr::read(self.ptr.add(i))) };
            if self.tr.on {
                self.tr.look(i);
                self.tr.set(i, unsafe { *new_ptr.add(i) });
            }
        }
        self.copies += self.len;
        if self.cap > 0 {                                      // 3. free the old one
            unsafe { dealloc(self.ptr as *mut u8, Layout::array::<T>(self.cap).unwrap()) };
        }
        self.ptr = new_ptr;
        self.cap = new_cap;
        self.grows += 1;
    }

    fn push(&mut self, v: T) {
        if self.len == self.cap {
            self.grow();
        }
        unsafe { ptr::write(self.ptr.add(self.len), v) };
        if self.tr.on {
            self.tr.set(self.len, v);
        }
        self.len += 1;
    }

    fn get(&self, i: usize) -> Option<T> {
        if i < self.len { Some(unsafe { *self.ptr.add(i) }) } else { None }
    }
}

impl<T> Drop for MyVec<T> {
    fn drop(&mut self) {
        if self.cap > 0 {
            unsafe { dealloc(self.ptr as *mut u8, Layout::array::<T>(self.cap).unwrap()) };
        }
    }
}

// copies made by n pushes under a policy, counted without allocating
fn count_copies(n: usize, p: Policy) -> (usize, usize) {
    let (mut cap, mut copies, mut grows) = (0usize, 0usize, 0usize);
    for len in 0..n {
        if len == cap {
            copies += len;
            cap = next_cap(cap, p);
            grows += 1;
        }
    }
    (copies, grows)
}

fn per_push_ns<F: FnMut(usize)>(n: usize, mut f: F) -> f64 {
    let mut best = f64::MAX;
    for _ in 0..3 {
        let t = Instant::now();
        f(n);
        best = best.min(t.elapsed().as_nanos() as f64 / n as f64);
    }
    best
}

fn main() {
    let mode = std::env::args().nth(1).unwrap_or_default();
    if mode == "trace" {
        let vals = [31, 41, 59, 26, 53, 58, 97, 93, 23, 84, 62, 64, 33];
        let mut v = MyVec::new(Policy::Double, Tracer::new());
        for x in vals {
            v.push(x);
        }
        println!("pushes {}  len {}  cap {}  grows {}  copies {}  v[12] = {}",
                 vals.len(), v.len, v.cap, v.grows, v.copies, v.get(12).unwrap());
    } else if mode == "cost" {
        let mut v = MyVec::new(Policy::Double, Tracer::off());
        let mut total = 0;
        let mut line = String::new();
        for k in 1..=40u32 {
            let before = v.copies;
            v.push(k);
            let cost = 1 + v.copies - before;            // one write + copies
            total += cost;
            line += &format!("{} ", cost);
        }
        println!("cost of push 1..40: {}", line.trim_end());
        println!("total {}  average {:.2} per push", total, total as f64 / 40.0);
        println!("{:>9} {:>22} {:>22} {:>22}", "n", "x2 copies (grows)", "x1.5 copies (grows)", "+16 copies (grows)");
        for n in [1_000usize, 10_000, 100_000, 1_000_000] {
            let f = |p| { let (c, g) = count_copies(n, p); format!("{} ({})", c, g) };
            println!("{:>9} {:>22} {:>22} {:>22}", n, f(Policy::Double), f(Policy::Half), f(Policy::Add(16)));
        }
    } else if mode == "time" {
        let n = 10_000_000;
        println!("ns per push, {} pushes of u32, best of 3", n);
        let std_new = per_push_ns(n, |n| {
            let mut v = Vec::new();
            for i in 0..n { v.push(i as u32); }
            black_box(&v);
        });
        let std_cap = per_push_ns(n, |n| {
            let mut v = Vec::with_capacity(n);
            for i in 0..n { v.push(i as u32); }
            black_box(&v);
        });
        let mine = per_push_ns(n, |n| {
            let mut v = MyVec::new(Policy::Double, Tracer::off());
            for i in 0..n { v.push(i as u32); }
            black_box(v.get(n - 1));
        });
        println!("  std Vec::new            {:.2}", std_new);
        println!("  std Vec::with_capacity  {:.2}", std_cap);
        println!("  MyVec, x2               {:.2}", mine);
        let m = 200_000;
        let add = per_push_ns(m, |n| {
            let mut v = MyVec::new(Policy::Add(16), Tracer::off());
            for i in 0..n { v.push(i as u32); }
            black_box(v.get(n - 1));
        });
        let dbl = per_push_ns(m, |n| {
            let mut v = MyVec::new(Policy::Double, Tracer::off());
            for i in 0..n { v.push(i as u32); }
            black_box(v.get(n - 1));
        });
        println!("ns per push, {} pushes", m);
        println!("  MyVec, x2               {:.2}", dbl);
        println!("  MyVec, +16              {:.2}", add);
    }
}
