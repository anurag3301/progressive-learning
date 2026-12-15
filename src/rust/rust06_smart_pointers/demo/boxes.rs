// boxes.rs: Box puts a value on the heap; sizes of the smart pointers.
use std::cell::{Cell, RefCell};
use std::mem::size_of;
use std::rc::{Rc, Weak};
use std::sync::Arc;

trait Shape {
    fn area(&self) -> f64;
}
struct Square(f64);
impl Shape for Square {
    fn area(&self) -> f64 {
        self.0 * self.0
    }
}

// A recursive type needs indirection: without Box its size would be infinite.
#[derive(Debug)]
enum List {
    Cons(i32, Box<List>),
    Nil,
}
use List::{Cons, Nil};

fn main() {
    let on_stack = 7;
    let b = Box::new(7);
    println!("stack i32 at {:p}, boxed i32 at {:p}", &on_stack, &*b);

    let list = Cons(1, Box::new(Cons(2, Box::new(Cons(3, Box::new(Nil))))));
    println!("{:?}", list);

    let s: Box<dyn Shape> = Box::new(Square(3.0));
    println!("area through Box<dyn Shape>: {}", s.area());

    println!("size_of (bytes, x86-64):");
    println!("  &i32               {}", size_of::<&i32>());
    println!("  Box<i32>           {}", size_of::<Box<i32>>());
    println!("  Option<Box<i32>>   {}", size_of::<Option<Box<i32>>>());
    println!("  Box<[i32]>         {}", size_of::<Box<[i32]>>());
    println!("  Box<dyn Shape>     {}", size_of::<Box<dyn Shape>>());
    println!("  Rc<i32>            {}", size_of::<Rc<i32>>());
    println!("  Weak<i32>          {}", size_of::<Weak<i32>>());
    println!("  Arc<i32>           {}", size_of::<Arc<i32>>());
    println!("  Cell<i32>          {}", size_of::<Cell<i32>>());
    println!("  RefCell<i32>       {}", size_of::<RefCell<i32>>());
    println!("  List               {}", size_of::<List>());
}
