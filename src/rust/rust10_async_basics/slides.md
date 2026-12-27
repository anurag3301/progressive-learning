<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c   source file (the word after the language is its path relative to demo/)
  ```sh         commands to type
  ```output     what they printed (real, from demo/out.txt)
-->

---

## What you need

**rustc** 1.68 or newer (`std::pin::pin!`). No crates, only the standard library. The output below is from rustc 1.75 on a small VPS (Ubuntu 24.04, 2 vCPU).

```output
$ rustc --version
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

- `strace` is only used to show that there is one thread.

---

## lazy.rs: a future does nothing until it is polled

```rust lazy.rs
// lazy.rs: calling an async fn runs nothing. Polling runs it.
use std::future::Future;
use std::pin::{pin, Pin};
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct Nobody; // a waker that does nothing: we poll by hand
impl Wake for Nobody {
    fn wake(self: Arc<Self>) {}
}

struct Countdown(u32); // a future written by hand
impl Future for Countdown {
    type Output = &'static str;
    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output> {
        if self.0 == 0 {
            return Poll::Ready("liftoff");
        }
        self.0 -= 1;
        cx.waker().wake_by_ref(); // "poll me again"
        Poll::Pending
    }
}

async fn launch() -> usize {
    println!("  launch: started");
    let word = Countdown(2).await;
    println!("  launch: got {word:?}");
    word.len()
}

fn main() {
    let mut fut = pin!(launch());
    println!("called launch(): nothing has run yet");
    let waker = Waker::from(Arc::new(Nobody));
    let mut cx = Context::from_waker(&waker);
    for i in 1.. {
        println!("poll number {i}");
        let state = fut.as_mut().poll(&mut cx);
        println!("  -> {state:?}");
        if state.is_ready() {
            break;
        }
    }
}
```

```sh
rustc -O --edition 2021 lazy.rs && ./lazy
```

```output
$ rustc -O --edition 2021 lazy.rs && ./lazy
called launch(): nothing has run yet
poll number 1
  launch: started
  -> Pending
poll number 2
  -> Pending
poll number 3
  launch: got "liftoff"
  -> Ready(7)
```

- Calling `launch()` prints nothing. The first `poll` starts it.
- `Countdown` is a complete hand-written future: `Pending` twice, then `Ready`.

---

## noawait.rs: the forgotten .await

```rust noawait.rs
// noawait.rs: the classic beginner mistake.
async fn save() {
    println!("saved");
}
async fn handler() {
    save(); // no .await: nothing happens
}
fn main() {
    let _ = handler();
}
```

```output
$ rustc --edition 2021 noawait.rs && ./noawait
warning: unused implementer of `Future` that must be used
 --> noawait.rs:6:5
  |
6 |     save(); // no .await: nothing happens
  |     ^^^^^^
  |
  = note: futures do nothing unless you `.await` or poll them
  = note: `#[warn(unused_must_use)]` on by default

warning: 1 warning emitted
```

- "saved" is never printed. The compiler warns: take it seriously.

---

## mini.rs: the executor

```rust mini.rs
// mini.rs: a complete async executor with timers, on one thread. std only.
use std::cell::{Cell, RefCell};
use std::collections::{BTreeMap, HashMap, VecDeque};
use std::future::Future;
use std::pin::Pin;
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Wake, Waker};
use std::time::{Duration, Instant};

type Queue = Arc<Mutex<VecDeque<usize>>>; // ids of the tasks that should be polled

// ---- the waker: "put my task back into the queue"
struct TaskWaker {
    id: usize,
    ready: Queue,
}
impl Wake for TaskWaker {
    fn wake(self: Arc<Self>) {
        self.ready.lock().unwrap().push_back(self.id);
    }
}

// ---- the executor: poll what is ready, sleep when nothing is
#[derive(Default)]
pub struct Executor {
    tasks: HashMap<usize, Pin<Box<dyn Future<Output = ()>>>>,
    ready: Queue,
    spawned: usize,
    pub polls: usize,
}
impl Executor {
    pub fn spawn(&mut self, f: impl Future<Output = ()> + 'static) {
        let id = self.spawned;
        self.spawned += 1;
        self.tasks.insert(id, Box::pin(f));
        self.ready.lock().unwrap().push_back(id); // poll it once to get it started
    }
    /// Runs until every task is finished. Returns the number of tasks that are stuck.
    pub fn run(&mut self) -> usize {
        loop {
            loop {
                let next = self.ready.lock().unwrap().pop_front(); // unlock before polling
                let Some(id) = next else { break };
                let Some(task) = self.tasks.get_mut(&id) else { continue };
                let waker = Waker::from(Arc::new(TaskWaker { id, ready: self.ready.clone() }));
                self.polls += 1;
                if task.as_mut().poll(&mut Context::from_waker(&waker)).is_ready() {
                    self.tasks.remove(&id);
                }
            }
            if self.tasks.is_empty() || !wait_for_timer() {
                return self.tasks.len();
            }
        }
    }
}

// ---- the timers: which waker to call, and when
thread_local! {
    static TIMERS: RefCell<BTreeMap<(Instant, u64), Waker>> = RefCell::default();
    static SERIAL: Cell<u64> = Cell::new(0); // two timers may have the same Instant
}
fn wait_for_timer() -> bool {
    let first = TIMERS.with(|t| t.borrow_mut().pop_first());
    let Some(((when, _), waker)) = first else { return false };
    std::thread::sleep(when.saturating_duration_since(Instant::now())); // the only place that waits
    waker.wake();
    true
}

pub struct Sleep(Instant);
pub fn sleep(ms: u64) -> Sleep {
    Sleep(Instant::now() + Duration::from_millis(ms))
}
impl Future for Sleep {
    type Output = ();
    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<()> {
        if Instant::now() >= self.0 {
            return Poll::Ready(());
        }
        let n = SERIAL.with(|s| s.replace(s.get() + 1));
        TIMERS.with(|t| t.borrow_mut().insert((self.0, n), cx.waker().clone()));
        Poll::Pending
    }
}
```

- **Waker**: puts the number of its task back into the queue.
- **Executor**: polls what is in the queue, and removes what is `Ready`.
- **Reactor**: a sorted map of timers. The thread sleeps only in `wait_for_timer()`.
- The lock on the queue is released before `poll`, because a task may wake itself while it is being polled.

---

## two.rs: two tasks

```rust two.rs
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
```

---

## Run it: concurrent, on one thread

```sh
rustc -O --edition 2021 two.rs && ./two
```

```output
$ rustc -O --edition 2021 two.rs && ./two
   0 ms  A: step 1
   0 ms  B: step 1
 100 ms  A: step 2
 150 ms  B: step 2
 200 ms  A: done
 300 ms  B: done
 300 ms  all finished: 6 polls, 0 stuck

$ strace -f -e trace=clone3,clock_nanosleep ./two 2>&1 | grep -vE ' ms  '
clock_nanosleep(CLOCK_REALTIME, 0, {tv_sec=0, tv_nsec=99948352}, 0x7ffe9e840c60) = 0
clock_nanosleep(CLOCK_REALTIME, 0, {tv_sec=0, tv_nsec=47781094}, 0x7ffe9e840c60) = 0
clock_nanosleep(CLOCK_REALTIME, 0, {tv_sec=0, tv_nsec=51588961}, 0x7ffe9e840c60) = 0
clock_nanosleep(CLOCK_REALTIME, 0, {tv_sec=0, tv_nsec=97398146}, 0x7ffe9e840c60) = 0
+++ exited with 0 +++
```

- 300 ms instead of 500 ms, with 6 polls.
- Four sleeps and no `clone3`: no second thread.

---

## Two mistakes: sequence and blocking

```output
$ ./two seq
   0 ms  A: step 1
 100 ms  A: step 2
 200 ms  A: done
 200 ms  B: step 1
 350 ms  B: step 2
 500 ms  B: done
 500 ms  all finished: 5 polls, 0 stuck

$ ./two block
   0 ms  A: step 1
 100 ms  A: step 2
 200 ms  A: done
 200 ms  B: step 1
 350 ms  B: step 2
 500 ms  B: done
 500 ms  all finished: 2 polls, 0 stuck
```

- `seq`: `.await` one after the other is not concurrent.
- `block`: `std::thread::sleep` stops the thread. Only 2 polls: no task gave control back.

---

## The broken contract

```output
$ ./two stuck
   0 ms  A: step 1
 100 ms  A: step 2
 200 ms  A: done
 200 ms  all finished: 4 polls, 1 stuck
```

- The second task returned `Pending` and never called its waker, so it is never polled again.
- This small executor can report it. A real runtime usually just waits forever.

---

## size.rs: what lives across an await

```rust size.rs
// size.rs: a future is a value. Its size is what must survive an .await.
use std::future::ready;
use std::mem::size_of_val;

async fn nothing() {}
async fn one(x: u64) -> u64 {
    ready(()).await;
    x + 1 // x is needed after the await
}
async fn across() -> usize {
    let buf = [1u8; 4096];
    ready(()).await;
    buf.len() // buf is needed after the await
}
async fn before() -> usize {
    let n = {
        let buf = [1u8; 4096];
        buf.len()
    }; // buf is gone here
    ready(()).await;
    n
}

fn main() {
    println!("nothing(): {:5} bytes", size_of_val(&nothing()));
    println!("one(1):    {:5} bytes", size_of_val(&one(1)));
    println!("across():  {:5} bytes", size_of_val(&across()));
    println!("before():  {:5} bytes", size_of_val(&before()));
}
```

```output
$ rustc -O --edition 2021 size.rs && ./size
nothing():     1 bytes
one(1):       24 bytes
across():   4098 bytes
before():     16 bytes
```

- A buffer that is needed after an `.await` becomes part of the future.
- The exact sizes depend on the compiler version.

---

## cancel.rs: drop means cancel

```rust cancel.rs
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
```

```output
$ rustc -O --edition 2021 cancel.rs && ./cancel
transfer: money taken from A
main: Pending, I give up
guard: cleaned up
main: the rest of transfer() never ran
```

- Destructors run, but the code after the `.await` never does.

---

## notsend.rs: a future that is not Send

This one does not compile, on purpose.

```rust notsend.rs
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
```

```output
$ rustc --edition 2021 notsend.rs
error: future cannot be sent between threads safely
  --> notsend.rs:8:5
   |
8  |     spawn_anywhere(async {
   |     ^^^^^^^^^^^^^^ future created by async block is not `Send`
   |
   = help: within `{async block@notsend.rs:8:20: 12:6}`, the trait `Send` is not implemented for `Rc<i32>`
note: future is not `Send` as this value is used across an await
  --> notsend.rs:10:19
   |
9  |         let shared = Rc::new(1);
   |             ------ has type `Rc<i32>` which is not `Send`
10 |         ready(()).await; // the task may continue on another thread
   |                   ^^^^^ await occurs here, with `shared` maybe used later
note: required by a bound in `spawn_anywhere`
  --> notsend.rs:5:50
   |
5  | fn spawn_anywhere(_f: impl Future<Output = ()> + Send + 'static) {}
   |                                                  ^^^^ required by this bound in `spawn_anywhere`

error: aborting due to previous error
```

- `Rc` lives across the `.await`, so it is part of the future. Use `Arc`, or drop it earlier.

---

## many.rs: tasks and threads

```rust many.rs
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
```

```sh
rustc -O --edition 2021 many.rs
./many tasks 300; ./many threads 300; ./many tasks 100000
```

```output
$ ./many tasks 300
300 tasks: 1.00 s, 1 thread(s), memory 1920 kB -> peak 2176 kB

$ ./many threads 300
300 threads: 1.02 s, 301 thread(s), memory 1920 kB -> peak 5120 kB

$ ./many tasks 100000
100000 tasks: 1.11 s, 1 thread(s), memory 1920 kB -> peak 21956 kB
```

- Measured on a small VPS. About 200 bytes per task here.
- The number of threads that you can start depends on the limits of your system.

---

## Cheat sheet

- `async fn` returns a future. Nothing runs before the first `poll`.
- `Pending` means: I have arranged that the waker will be called.
- `Waker::from(Arc<impl Wake>)` makes a waker without unsafe code.
- `.await` in sequence is sequential. Use tasks or a join for concurrency.
- Never block inside a task: no `std::thread::sleep`, no long loops.
- Dropping a future cancels it at its current `.await`.
- Large values across an `.await` make the future large.
- Multi-threaded runtimes need futures that are `Send`.

Next: **crypto10_secure_boot**, secure boot chains.
