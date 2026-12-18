// cell.rs: "fine, use interior mutability": Cell lets a shared & reference mutate.
// Cell is not Sync, so &Cell cannot be shared between threads: no compile.
use std::cell::Cell;
use std::thread;

fn main() {
    let counter = Cell::new(0u64);
    thread::scope(|s| {
        for _ in 0..2 {
            s.spawn(|| {
                for _ in 0..1_000_000 {
                    counter.set(counter.get() + 1);
                }
            });
        }
    });
    println!("counter = {}", counter.get());
}
