// cycle.rs: the same tree with a strong (Rc) parent link. Parent and child
// keep each other alive, so neither is ever dropped: a leak, in safe Rust.
use std::cell::RefCell;
use std::rc::Rc;

struct Node {
    name: String,
    parent: RefCell<Option<Rc<Node>>>,
    children: RefCell<Vec<Rc<Node>>>,
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("drop {}", self.name);
    }
}

fn node(name: &str) -> Rc<Node> {
    Rc::new(Node { name: name.to_string(), parent: RefCell::new(None), children: RefCell::new(Vec::new()) })
}

fn main() {
    let root = node("root");
    let etc = node("etc");
    *etc.parent.borrow_mut() = Some(Rc::clone(&root)); // strong link up: a cycle
    root.children.borrow_mut().push(Rc::clone(&etc));
    println!("root strong {}, etc strong {}", Rc::strong_count(&root), Rc::strong_count(&etc));
    drop(etc);
    println!("-- dropping root");
    drop(root);
    println!("-- end of main (no drop lines above: both nodes leaked)");
}
