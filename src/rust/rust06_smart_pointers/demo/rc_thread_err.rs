// rc_thread_err.rs: does not compile on purpose. Rc's count is not atomic,
// so Rc is not Send and cannot move to another thread.
use std::rc::Rc;
use std::thread;

fn main() {
    let data = Rc::new(5);
    let d = Rc::clone(&data);
    let h = thread::spawn(move || println!("{}", d));
    h.join().unwrap();
}
