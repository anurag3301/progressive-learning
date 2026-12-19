// rc_mut_err.rs: does not compile on purpose. Rc gives shared (&) access only.
use std::rc::Rc;

fn main() {
    let a = Rc::new(vec![1, 2, 3]);
    let b = Rc::clone(&a);
    b.push(4);
    println!("{:?}", a);
}
