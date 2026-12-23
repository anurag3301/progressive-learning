// powers.rs: the five unsafe superpowers
static mut CALLS: u32 = 0;

unsafe fn bump() -> u32 {       // (2)
    CALLS += 1;                 // (3)
    CALLS
}

unsafe trait Zeroable {}
unsafe impl Zeroable for u64 {} // (4)

#[repr(C)]
union Bits { f: f32, u: u32 }   // (5)

fn main() {
    let mut x = 10i32;
    let p = &mut x as *mut i32;
    unsafe {
        *p += 1;                // (1)
        println!("x = {}", *p);
        println!("bump() = {}", bump());
        println!("bump() = {}", bump());
        let b = Bits { f: 1.0 };
        println!("1.0 as bits = {:#x}", b.u);
    }
    let v = vec![1, 2, 3];
    // caller promises 1 < len
    let s = unsafe { *v.get_unchecked(1) };
    println!("get_unchecked(1) = {s}");
}
