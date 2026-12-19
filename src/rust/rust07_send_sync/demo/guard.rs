// guard.rs: a MutexGuard is not Send. A lock taken on one thread must be
// released on that thread (pthread mutexes require it), so the guard cannot move.
use std::sync::Mutex;
use std::thread;

fn main() {
    let m = Mutex::new(0u64);
    thread::scope(|s| {
        let g = m.lock().unwrap();
        s.spawn(move || {
            println!("value = {}", *g);
        });
    });
}
