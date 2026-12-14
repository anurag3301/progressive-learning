// mono.rs: a generic function becomes one machine-code copy per type it is used with.
trait Shape {
    fn area(&self) -> f64;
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
        3.14159 * self.r * self.r
    }
}
impl Shape for Rect {
    fn area(&self) -> f64 {
        self.w * self.h
    }
}

#[inline(never)]
fn total<T: Shape>(xs: &[T]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

#[inline(never)]
fn total_dyn(xs: &[&dyn Shape]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

fn main() {
    let cs = [Circle { r: 1.0 }, Circle { r: 2.0 }];
    let rs = [Rect { w: 1.0, h: 2.0 }];
    let mixed: [&dyn Shape; 2] = [&cs[0], &rs[0]];
    println!("{:.3} {:.3} {:.3}", total(&cs), total(&rs), total_dyn(&mixed));
}
