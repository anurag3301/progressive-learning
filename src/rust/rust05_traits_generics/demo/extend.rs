// extend.rs: implement a std trait for our type, and our trait for a std type.
use std::fmt;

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

// a std trait for our type: now println!("{}") works on Circle
impl fmt::Display for Circle {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "Circle(r={})", self.r)
    }
}

// our trait for a type we did not write: a (w, h) tuple is a rectangle
impl Shape for (f64, f64) {
    fn area(&self) -> f64 {
        self.0 * self.1
    }
}

// impl Trait in argument position: short for a generic <T: Shape + Display>
fn report(s: &(impl Shape + fmt::Display)) {
    println!("{s}: area {:.2}", s.area());
}

// the same bound written with a where clause
fn sum_areas<T>(xs: &[T]) -> f64
where
    T: Shape,
{
    xs.iter().map(|s| s.area()).sum()
}

fn main() {
    report(&Circle { r: 2.0 });
    println!("tuple area: {}", (2.0, 4.5).area());
    println!("sum: {}", sum_areas(&[(1.0, 2.0), (3.0, 4.0)]));
}
