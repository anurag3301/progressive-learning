// shapes.rs: one trait, two types, a default method, and both dispatch styles.
use std::f64::consts::PI;
use std::mem::size_of;

trait Shape {
    fn area(&self) -> f64; // required
    fn name(&self) -> String {
        // provided (default)
        String::from("shape")
    }
}

struct Circle {
    r: f64,
}
struct Rect {
    w: f64,
    h: f64,
}

impl Shape for Circle {
    fn area(&self) -> f64 {
        PI * self.r * self.r
    }
    fn name(&self) -> String {
        format!("circle r={}", self.r)
    }
}

impl Shape for Rect {
    fn area(&self) -> f64 {
        self.w * self.h
    } // keeps the default name()
}

// static dispatch: one copy of this function per T (monomorphization)
fn describe<T: Shape>(s: &T) -> String {
    format!("{} has area {:.2}", s.name(), s.area())
}

// dynamic dispatch: one copy; the call goes through a vtable
fn describe_dyn(s: &dyn Shape) -> String {
    format!("{} has area {:.2}", s.name(), s.area())
}

fn main() {
    let c = Circle { r: 1.0 };
    let r = Rect { w: 2.0, h: 3.0 };
    println!("{}", describe(&c));
    println!("{}", describe(&r));
    println!("{}", describe_dyn(&c));

    // one Vec holds different types only behind a pointer to dyn Shape
    let all: Vec<Box<dyn Shape>> = vec![Box::new(c), Box::new(r), Box::new(Circle { r: 0.5 })];
    let total: f64 = all.iter().map(|s| s.area()).sum();
    println!("{} shapes, total area {:.2}", all.len(), total);

    println!("size_of &Circle        = {}", size_of::<&Circle>());
    println!("size_of &dyn Shape     = {}", size_of::<&dyn Shape>());
    println!("size_of Box<dyn Shape> = {}", size_of::<Box<dyn Shape>>());
}
