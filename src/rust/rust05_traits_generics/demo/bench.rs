// bench.rs: sum the areas of 1,000,000 circles: generic, &dyn, and Box<dyn>.
use std::hint::black_box;
use std::time::Instant;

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

fn total<T: Shape>(xs: &[T]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

fn total_dyn(xs: &[&dyn Shape]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

fn total_box(xs: &[Box<dyn Shape>]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

fn main() {
    const N: usize = 1_000_000;
    let plain: Vec<Circle> = (0..N).map(|i| Circle { r: (i % 100) as f64 }).collect();
    let boxed: Vec<Box<dyn Shape>> = (0..N)
        .map(|i| Box::new(Circle { r: (i % 100) as f64 }) as Box<dyn Shape>)
        .collect();
    // same circles as `plain`, seen through &dyn: only the call is dynamic
    let refs: Vec<&dyn Shape> = plain.iter().map(|c| c as &dyn Shape).collect();
    for round in 0..5 {
        let t = Instant::now();
        let a = total(black_box(&plain));
        let ts = t.elapsed();
        let t = Instant::now();
        let b = total_dyn(black_box(&refs));
        let td = t.elapsed();
        let t = Instant::now();
        let c = total_box(black_box(&boxed));
        let tb = t.elapsed();
        println!(
            "round {round}: static {:6.3} ms  &dyn {:6.3} ms  Box<dyn> {:6.3} ms  same sum: {}",
            ts.as_secs_f64() * 1e3,
            td.as_secs_f64() * 1e3,
            tb.as_secs_f64() * 1e3,
            a == b && b == c
        );
    }
}
