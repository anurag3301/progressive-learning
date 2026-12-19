// racy.rs: the same program in Rust. It does not compile.
use std::thread;

fn main() {
    let mut counter = 0u64;
    let a = thread::spawn(|| {
        for _ in 0..1_000_000 {
            counter += 1;
        }
    });
    let b = thread::spawn(|| {
        for _ in 0..1_000_000 {
            counter += 1;
        }
    });
    a.join().unwrap();
    b.join().unwrap();
    println!("counter = {counter}");
}
