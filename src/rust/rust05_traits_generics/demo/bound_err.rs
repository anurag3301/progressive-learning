// bound_err.rs: calling a generic function with a type that lacks the trait.
trait Shape {
    fn area(&self) -> f64;
}
struct Circle {
    r: f64,
}
impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.r * self.r
    }
}
struct Triangle {
    b: f64,
    h: f64,
} // no impl Shape

fn describe<T: Shape>(s: &T) -> f64 {
    s.area()
}

fn main() {
    let c = Circle { r: 1.0 };
    let t = Triangle { b: 2.0, h: 3.0 };
    println!("{}", describe(&c));
    println!("{} {}", describe(&t), t.b * t.h);
}
