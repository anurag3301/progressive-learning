// dsa02: a reference into a Vec cannot survive a push (which may reallocate).
// This file does not compile, on purpose.
fn main() {
    let mut v = vec![1, 2, 3, 4];
    let first = &v[0];
    v.push(5);                       // may move the buffer
    println!("{}", first);           // would read freed memory
}
