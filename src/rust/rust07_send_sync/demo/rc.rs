// rc.rs: share the counter with Rc<Mutex<..>> and a 'static thread::spawn.
// Rc's reference count is not atomic, so Rc is not Send: no compile.
use std::rc::Rc;
use std::sync::Mutex;
use std::thread;

fn main() {
    let counter = Rc::new(Mutex::new(0u64));
    let c = Rc::clone(&counter);
    let t = thread::spawn(move || {
        *c.lock().unwrap() += 1;
    });
    t.join().unwrap();
    println!("counter = {}", *counter.lock().unwrap());
}
