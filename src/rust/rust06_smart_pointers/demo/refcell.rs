// refcell.rs: interior mutability. Cell for Copy values, RefCell with
// borrow rules checked at run time.
use std::cell::{Cell, RefCell};
use std::rc::Rc;

fn main() {
    // Cell: get and set through a shared reference; no references into it.
    let hits = Cell::new(0);
    let r1 = &hits;
    let r2 = &hits;
    r1.set(r1.get() + 1);
    r2.set(r2.get() + 1);
    println!("Cell after two shared bumps: {}", hits.get());

    // Rc<RefCell<T>>: shared ownership plus mutation.
    let log = Rc::new(RefCell::new(Vec::new()));
    let writer = Rc::clone(&log);
    writer.borrow_mut().push("started");
    writer.borrow_mut().push("connected");
    println!("log = {:?}", log.borrow());

    // The rules are the same as the borrow checker's, checked when the program runs.
    let r = log.borrow();
    println!("while borrowed: try_borrow_mut is_err = {}", log.try_borrow_mut().is_err());
    println!("a second shared borrow is fine: len = {}", log.borrow().len());
    drop(r);
    println!("after drop:     try_borrow_mut is_err = {}", log.try_borrow_mut().is_err());

    // Break the rule with borrow_mut and the program panics.
    let first = log.borrow();
    println!("first entry: {}", first[0]);
    log.borrow_mut().push("oops"); // panics: `first` is still alive
    println!("never printed");
}
