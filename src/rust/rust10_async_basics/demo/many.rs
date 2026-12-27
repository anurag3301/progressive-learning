// many.rs: N things that wait one second, as tasks or as threads.
mod mini;
use std::time::{Duration, Instant};

fn status(key: &str) -> String {
    let s = std::fs::read_to_string("/proc/self/status").unwrap();
    let l = s.lines().find(|l| l.starts_with(key)).unwrap();
    l[key.len()..].trim().to_string()
}

fn main() {
    let mode = std::env::args().nth(1).unwrap();
    let n: usize = std::env::args().nth(2).unwrap().parse().unwrap();
    let before = status("VmRSS:");
    let t0 = Instant::now();
    let threads;
    if mode == "tasks" {
        let mut ex = mini::Executor::default();
        for _ in 0..n {
            ex.spawn(async { mini::sleep(1000).await });
        }
        ex.run();
        threads = status("Threads:");
    } else {
        let v: Vec<_> = (0..n).map(|_| std::thread::spawn(|| std::thread::sleep(Duration::from_secs(1)))).collect();
        threads = status("Threads:");
        v.into_iter().for_each(|h| h.join().unwrap());
    }
    println!("{n} {mode}: {:.2} s, {threads} thread(s), memory {before} -> peak {}",
             t0.elapsed().as_secs_f64(), status("VmHWM:"));
}
