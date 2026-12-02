// rust02: RefCell moves the borrow check to run time. Breaking the rule panics.
use std::cell::RefCell;

fn main() {
    let v = RefCell::new(vec![1, 2, 3]);
    {
        let r = v.borrow();
        println!("borrowed: {:?}", *r);
    } // shared borrow released here
    v.borrow_mut().push(4);
    println!("after push: {:?}", v.borrow());

    let r = v.borrow();
    println!("len while borrowed: {}", r.len());
    v.borrow_mut().push(5); // a shared borrow is still alive: panics
    println!("never printed {}", r.len());
}
