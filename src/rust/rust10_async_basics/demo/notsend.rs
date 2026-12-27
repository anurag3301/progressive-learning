// notsend.rs: does not compile. A multi-threaded executor needs futures that are Send.
use std::future::{ready, Future};
use std::rc::Rc;

fn spawn_anywhere(_f: impl Future<Output = ()> + Send + 'static) {}

fn main() {
    spawn_anywhere(async {
        let shared = Rc::new(1);
        ready(()).await; // the task may continue on another thread
        println!("{shared}");
    });
}
