// dangling.rs: unsafe code that compiles, runs, and is wrong.
fn main() {
    let p: *const u64 = {
        let b = Box::new(0xC0FFEEu64);
        &*b as *const u64        // a raw pointer into the box
    };                           // the box is freed here
    let v = unsafe { *p };       // use after free: UB
    println!("read {v:#x} after free");
}
