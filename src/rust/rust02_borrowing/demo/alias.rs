// rust02: what "no aliasing for &mut" buys the optimizer.
// Two &mut parameters can never point at the same i32, so rustc marks them
// noalias and LLVM may return the constant 1 without reloading *a.
#[no_mangle]
pub fn store_two(a: &mut i32, b: &mut i32) -> i32 {
    *a = 1;
    *b = 2;
    *a
}
