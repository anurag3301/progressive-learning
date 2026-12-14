// objsafe.rs: a trait with a method returning Self cannot be used as dyn.
trait Shape {
    fn area(&self) -> f64;
    fn scaled(&self, k: f64) -> Self;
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
    let c = Circle { r: 1.0 };
    let s: &dyn Shape = &c;
    println!("{}", s.area());
}
