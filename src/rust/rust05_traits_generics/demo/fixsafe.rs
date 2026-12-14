// fixsafe.rs: `where Self: Sized` keeps scaled() but leaves it out of the vtable.
trait Shape {
    fn area(&self) -> f64;
    fn scaled(&self, k: f64) -> Self
    where
        Self: Sized;
}
struct Circle {
    r: f64,
}
impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.r * self.r
    }
    fn scaled(&self, k: f64) -> Self {
        Circle { r: self.r * k }
    }
}

fn main() {
    let c = Circle { r: 1.0 }.scaled(2.0); // fine on the concrete type
    let s: &dyn Shape = &c; // and the trait can be used as dyn again
    println!("area {:.3}", s.area());
}
