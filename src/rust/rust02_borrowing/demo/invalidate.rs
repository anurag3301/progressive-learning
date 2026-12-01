// rust02: the same iterator-invalidation bug in Rust. rustc rejects it (E0502).
fn main() {
    let mut v = vec![1, 2, 3, 4];
    for x in &v {
        if x % 2 == 0 {
            v.push(x * 10); // mutable borrow while the loop's shared borrow is alive
        }
    }
    println!("{:?}", v);
}
