// dsa03: a doubly linked node in safe Rust. Each node is pointed at by two
// neighbours, so plain Box (one owner) cannot express it. This does not compile.
struct Node {
    val: u32,
    next: Option<Box<Node>>,
    prev: Option<Box<Node>>,
}

fn main() {
    let mut a = Box::new(Node { val: 1, next: None, prev: None });
    let b = Box::new(Node { val: 2, next: None, prev: Some(a) });
    a.next = Some(b);
    println!("{}", a.val);
}
