// body_err.rs: a generic body may only use what its bounds promise.
trait Shape {
    fn area(&self) -> f64;
}

fn bigger<T: Shape>(a: &T, b: &T) -> f64 {
    if a.area() > b.area() {
        a.perimeter()
    } else {
        b.area()
    }
}

fn main() {}
