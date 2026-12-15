// rc.rs: shared ownership with Rc, and the counts it keeps.
use std::rc::Rc;

struct Config {
    name: String,
}
impl Drop for Config {
    fn drop(&mut self) {
        println!("drop Config {}", self.name);
    }
}

fn main() {
    let a = Rc::new(Config { name: "prod".to_string() });
    println!("after new:    strong = {}", Rc::strong_count(&a));
    let b = Rc::clone(&a); // copies a pointer, bumps the count; no deep copy
    println!("after clone:  strong = {}, same box: {}", Rc::strong_count(&a), Rc::ptr_eq(&a, &b));
    {
        let c = Rc::clone(&a);
        println!("in a block:   strong = {}, name = {}", Rc::strong_count(&c), c.name);
    }
    println!("block ended:  strong = {}", Rc::strong_count(&a));
    drop(a);
    println!("dropped a:    strong = {}", Rc::strong_count(&b));
    drop(b);
    println!("end of main");
}
