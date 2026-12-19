// scoped.rs: scoped threads may borrow from main, so the lifetime problem is gone.
// But two threads still want `&mut counter` at once: still no compile.
use std::thread;

fn main() {
    let mut counter = 0u64;
    thread::scope(|s| {
        s.spawn(|| {
            for _ in 0..1_000_000 {
                counter += 1;
            }
        });
        s.spawn(|| {
            for _ in 0..1_000_000 {
                counter += 1;
            }
        });
    });
    println!("counter = {counter}");
}
