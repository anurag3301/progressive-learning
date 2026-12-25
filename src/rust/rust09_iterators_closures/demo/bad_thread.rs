// bad_thread.rs: a closure that borrows a local cannot outlive it (rust09).
use std::thread;

fn main() {
    let data = vec![1, 2, 3];
    let h = thread::spawn(|| println!("{}", data.len()));
    h.join().unwrap();
}
