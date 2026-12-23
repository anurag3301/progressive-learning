// layout.rs: Rust may reorder fields; #[repr(C)] keeps C's.
use std::mem::{align_of, size_of};

struct Plain { a: u8, b: u32, c: u8 }

#[repr(C)]
struct AsC { a: u8, b: u32, c: u8 }

fn main() {
    println!("Plain: size {} align {}",
             size_of::<Plain>(), align_of::<Plain>());
    println!("AsC:   size {} align {}",
             size_of::<AsC>(), align_of::<AsC>());
    let p = Plain { a: 1, b: 2, c: 3 };
    let base = &p as *const Plain as usize;
    let off = |a: usize| a - base;
    println!("Plain offsets: a={} b={} c={}",
             off(&p.a as *const u8 as usize),
             off(&p.b as *const u32 as usize),
             off(&p.c as *const u8 as usize));
    println!("Option<&u8>: {} bytes, Option<Box<u8>>: {} bytes",
             size_of::<Option<&u8>>(),
             size_of::<Option<Box<u8>>>());
}
