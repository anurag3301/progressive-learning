// two.rs: two tasks on our own executor.
//   ./two         two tasks, each sleeps twice
//   ./two seq     the same work in one task, awaited one after the other
//   ./two block   two tasks, but the waiting blocks the thread
//   ./two stuck   a future that returns Pending and never calls its waker
mod mini;
use mini::{sleep, Executor};
use std::time::{Duration, Instant};

async fn work(name: &'static str, ms: u64, t0: Instant) {
    for step in 1..=2 {
        println!("{:4} ms  {name}: step {step}", t0.elapsed().as_millis());
        sleep(ms).await;
    }
    println!("{:4} ms  {name}: done", t0.elapsed().as_millis());
}

async fn rude(name: &'static str, ms: u64, t0: Instant) {
    for step in 1..=2 {
        println!("{:4} ms  {name}: step {step}", t0.elapsed().as_millis());
        std::thread::sleep(Duration::from_millis(ms)); // BUG: no .await, the thread stops
    }
    println!("{:4} ms  {name}: done", t0.elapsed().as_millis());
}

fn main() {
    let t0 = Instant::now();
    let mut ex = Executor::default();
    match std::env::args().nth(1).as_deref() {
        Some("seq") => ex.spawn(async move {
            work("A", 100, t0).await;
            work("B", 150, t0).await;
        }),
        Some("block") => {
            ex.spawn(rude("A", 100, t0));
            ex.spawn(rude("B", 150, t0));
        }
        Some("stuck") => {
            ex.spawn(work("A", 100, t0));
            ex.spawn(std::future::poll_fn(|_cx| std::task::Poll::Pending)); // BUG: no wake
        }
        _ => {
            ex.spawn(work("A", 100, t0));
            ex.spawn(work("B", 150, t0));
        }
    }
    let stuck = ex.run();
    println!("{:4} ms  all finished: {} polls, {stuck} stuck", t0.elapsed().as_millis(), ex.polls);
}
