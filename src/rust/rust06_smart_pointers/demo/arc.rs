// arc.rs: Arc shares across threads (atomic counts); Mutex adds mutation.
use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let total = Arc::new(Mutex::new(0u64));
    let mut handles = Vec::new();
    for t in 0..4 {
        let total = Arc::clone(&total);
        handles.push(thread::spawn(move || {
            for _ in 0..100_000 {
                *total.lock().unwrap() += 1;
            }
            t
        }));
    }
    println!("strong count right after spawning: {}", Arc::strong_count(&total));
    for h in handles {
        h.join().unwrap();
    }
    println!("after join: strong = {}, total = {}", Arc::strong_count(&total), *total.lock().unwrap());
}
