// cancel.rs: dropping a future cancels it, at the .await where it was waiting.
use std::future::{pending, Future};
use std::sync::Arc;
use std::task::{Context, Wake, Waker};

struct Nobody;
impl Wake for Nobody {
    fn wake(self: Arc<Self>) {}
}

struct Guard;
impl Drop for Guard {
    fn drop(&mut self) {
        println!("guard: cleaned up");
    }
}

async fn transfer() {
    let _guard = Guard;
    println!("transfer: money taken from A");
    pending::<()>().await; // waits for the network, forever
    println!("transfer: money given to B");
}

fn main() {
    let waker = Waker::from(Arc::new(Nobody));
    let mut fut = Box::pin(transfer());
    let state = fut.as_mut().poll(&mut Context::from_waker(&waker));
    println!("main: {state:?}, I give up");
    drop(fut);
    println!("main: the rest of transfer() never ran");
}
