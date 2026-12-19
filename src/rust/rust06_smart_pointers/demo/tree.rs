// tree.rs: a tree whose children are owned (Rc) and whose parent links are
// not (Weak), so dropping the root frees everything.
use std::cell::RefCell;
use std::rc::{Rc, Weak};

struct Node {
    name: String,
    parent: RefCell<Weak<Node>>,
    children: RefCell<Vec<Rc<Node>>>,
}

impl Node {
    fn new(name: &str) -> Rc<Node> {
        Rc::new(Node {
            name: name.to_string(),
            parent: RefCell::new(Weak::new()),
            children: RefCell::new(Vec::new()),
        })
    }
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("drop {}", self.name);
    }
}

fn add_child(parent: &Rc<Node>, child: &Rc<Node>) {
    *child.parent.borrow_mut() = Rc::downgrade(parent); // weak link up
    parent.children.borrow_mut().push(Rc::clone(child)); // strong link down
}

fn path(node: &Rc<Node>) -> String {
    let mut parts = vec![node.name.clone()];
    let mut cur = node.parent.borrow().upgrade(); // Option<Rc<Node>>
    while let Some(p) = cur {
        parts.push(p.name.clone());
        cur = p.parent.borrow().upgrade();
    }
    parts.reverse();
    parts.join("/")
}

fn counts(n: &Rc<Node>) -> String {
    format!("{}: strong {}, weak {}", n.name, Rc::strong_count(n), Rc::weak_count(n))
}

fn main() {
    let root = Node::new("root");
    let etc = Node::new("etc");
    let conf = Node::new("app.conf");
    add_child(&root, &etc);
    add_child(&etc, &conf);

    println!("{}", counts(&root));
    println!("{}", counts(&etc));
    println!("{}", counts(&conf));
    println!("path of conf: {}", path(&conf));

    let leaf = Rc::clone(&conf); // keep one leaf alive past the tree
    drop(conf);
    drop(etc);
    println!("-- dropping root");
    drop(root);
    println!("-- root is gone; leaf still alive: {}", leaf.name);
    println!("leaf's parent upgrade: {:?}", leaf.parent.borrow().upgrade().map(|p| p.name.clone()));
    println!("-- end of main");
}
