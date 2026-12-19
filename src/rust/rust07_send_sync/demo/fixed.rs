// fixed.rs: four correct versions of the counter, each timed.
// usage: ./fixed [iterations per thread]   (2 threads)
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::mpsc;
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::Instant;

fn arc_mutex(n: u64) -> u64 {
    let counter = Arc::new(Mutex::new(0u64));
    let mut handles = Vec::new();
    for _ in 0..2 {
        let c = Arc::clone(&counter); // one owner per thread
        handles.push(thread::spawn(move || {
            for _ in 0..n {
                *c.lock().unwrap() += 1; // lock, add, unlock
            }
        }));
    }
    for h in handles {
        h.join().unwrap();
    }
    let v = *counter.lock().unwrap();
    v
}

fn scoped_atomic(n: u64) -> u64 {
    let counter = AtomicU64::new(0);
    thread::scope(|s| {
        for _ in 0..2 {
            s.spawn(|| {
                for _ in 0..n {
                    counter.fetch_add(1, Ordering::Relaxed); // one lock add
                }
            });
        }
    }); // every scoped thread is joined here
    counter.load(Ordering::Relaxed)
}

fn channel(n: u64) -> u64 {
    let (tx, rx) = mpsc::channel::<u64>();
    for _ in 0..2 {
        let tx = tx.clone();
        thread::spawn(move || {
            let mut local = 0u64;
            for _ in 0..n {
                local = std::hint::black_box(local + 1);
            }
            tx.send(local).unwrap(); // the value moves to the receiver
        });
    }
    drop(tx); // otherwise rx would wait forever for more senders
    rx.iter().sum()
}

fn local_sums(n: u64) -> u64 {
    thread::scope(|s| {
        let hs: Vec<_> = (0..2)
            .map(|_| {
                s.spawn(move || {
                    let mut local = 0u64;
                    for _ in 0..n {
                        local = std::hint::black_box(local + 1);
                    }
                    local
                })
            })
            .collect();
        hs.into_iter().map(|h| h.join().unwrap()).sum()
    })
}

fn main() {
    let n: u64 = std::env::args().nth(1).map_or(1_000_000, |s| s.parse().unwrap());
    let runs: [(&str, fn(u64) -> u64); 4] = [
        ("Arc<Mutex<u64>>", arc_mutex),
        ("AtomicU64 + scope", scoped_atomic),
        ("mpsc channel", channel),
        ("per-thread sums", local_sums),
    ];
    for (name, f) in runs {
        let t = Instant::now();
        let v = f(n);
        println!("{name:<18} counter = {v}   {:>8.2} ms", t.elapsed().as_secs_f64() * 1e3);
    }
}
