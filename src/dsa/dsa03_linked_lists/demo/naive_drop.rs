// dsa03: the same list WITHOUT a hand-written Drop. Dropping the head Box drops
// the next Box inside it, recursively: one stack frame per node.
//   ./naive_drop N   build N nodes on a thread with a 256 KiB stack, then drop them
type Link = Option<Box<Node>>;

struct Node {
    val: u32,
    next: Link,
}

fn main() {
    let n: u32 = std::env::args().nth(1).unwrap().parse().unwrap();
    let h = std::thread::Builder::new().stack_size(256 * 1024).spawn(move || {
        let mut head: Link = None;
        for i in 0..n {
            head = Some(Box::new(Node { val: i, next: head }));
        }
        println!("built {} nodes, first value {}, dropping", n, head.as_ref().unwrap().val);
        drop(head);
        println!("dropped");
    }).unwrap();
    h.join().unwrap();
}
