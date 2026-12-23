// raw.rs: making a raw pointer is safe; reading through
// it is not. Does not compile, on purpose (E0133).
fn main() {
    let x = 42u32;
    let p: *const u32 = &x;   // fine: make a raw pointer
    println!("p = {:p}", p);  // fine: print the address
    let v = *p;               // error: needs unsafe
    println!("v = {v}");
}
