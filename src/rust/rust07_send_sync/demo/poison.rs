// poison.rs: a thread panics while it holds the lock. The Mutex is "poisoned",
// and the next lock() returns Err, so nobody silently uses half-updated data.
use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let data = Arc::new(Mutex::new(vec![1, 2, 3]));
    let d = Arc::clone(&data);
    let r = thread::spawn(move || {
        let mut v = d.lock().unwrap();
        v.push(4);
        panic!("oops, halfway through an update");
    })
    .join();
    println!("thread result: is_err = {}", r.is_err());
    match data.lock() {
        Ok(v) => println!("lock ok: {:?}", *v),
        Err(e) => {
            println!("lock() = Err: {}", e);
            println!("data is still there: {:?}", *e.into_inner());
        }
    };
}
