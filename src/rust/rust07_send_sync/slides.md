<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
Several rustc commands fail on purpose.
-->

---

## What you need

**rustc** (no Cargo needed) and **g++** for the C++ comparison. These outputs are from a small VPS (2 vCPU Xeon E5-2680 v4, Ubuntu 24.04):

```sh
rustc --version
g++ --version | head -1
```

```output
$ rustc --version
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)

$ g++ --version | head -1
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Each `.rs` file is a standalone program. Five of them are meant **not** to compile: the compiler errors are the lesson.

---

## racy.cpp: a data race that compiles

Two threads increment one plain `long` a million times each.

```cpp racy.cpp
// racy.cpp: two threads increment one plain int, a data race (undefined behaviour).
// It compiles without a single warning.
#include <cstdio>
#include <thread>

int main() {
    long counter = 0;
    auto work = [&counter] {
        for (int i = 0; i < 1'000'000; ++i)
            counter += 1;            // load, add, store: not atomic
    };
    std::thread a(work), b(work);
    a.join();
    b.join();
    std::printf("counter = %ld (expected 2000000)\n", counter);
}
```

```sh
g++ -std=c++20 -O0 -Wall -Wextra -pthread racy.cpp -o racy
./racy; ./racy; ./racy
```

```output
$ g++ -std=c++20 -O0 -Wall -Wextra -pthread racy.cpp -o racy

$ ./racy; ./racy; ./racy
counter = 1759136 (expected 2000000)
counter = 1916438 (expected 2000000)
counter = 1490657 (expected 2000000)
```

- No warning, and a different wrong answer each run: increments are lost when the two load-add-store sequences interleave.
- A data race is undefined behaviour in C++.

---

## -O2 hides the race



```sh
g++ -std=c++20 -O2 -Wall -Wextra -pthread racy.cpp -o racy2
./racy2; ./racy2; ./racy2
g++ -std=c++20 -O2 -pthread -S -o - racy.cpp | grep -E 'addq.*1000000'
```

```output
$ ./racy2; ./racy2; ./racy2
counter = 2000000 (expected 2000000)
counter = 2000000 (expected 2000000)
counter = 2000000 (expected 2000000)

$ g++ -std=c++20 -O2 -pthread -S -o - racy.cpp | grep -E 'addq.*1000000'
	addq	$1000000, (%rax)
```

- The loop became one `addq $1000000`: each thread does a single read-modify-write, so they rarely collide.
- Still a race; it just passes your tests.

---

## ThreadSanitizer

TSan finds the race at run time, if it happens during that run.

```sh
g++ -std=c++20 -O1 -g -fsanitize=thread -pthread racy.cpp -o racy_tsan
./racy_tsan 2>&1 | head -3
```

```output
$ ./racy_tsan 2>&1 | head -3
==================
WARNING: ThreadSanitizer: data race (pid=786279)
  Read of size 8 at 0x7ffffcc071e8 by thread T2:
```

- On this kernel TSan sometimes fails to start with `FATAL: ThreadSanitizer: unexpected memory mapping` (it did on a first run here). `setarch -R` (no address randomisation) works around it:

```sh
setarch -R ./racy_tsan 2>&1 | head -24
```

```output
$ setarch -R ./racy_tsan 2>&1 | head -24
==================
WARNING: ThreadSanitizer: data race (pid=786285)
  Read of size 8 at 0x7fffffffe4f8 by thread T2:
    #0 operator() /home/anurag/progressive-learning/src/rust/rust07_send_sync/demo/racy.cpp:10 (racy_tsan+0x1340) (BuildId: 3705380a1190e5d498beb9a0e51786216ae4d809)
    #1 __invoke_impl<void, main()::<lambda()> > /usr/include/c++/13/bits/invoke.h:61 (racy_tsan+0x1340)
    #2 __invoke<main()::<lambda()> > /usr/include/c++/13/bits/invoke.h:96 (racy_tsan+0x1340)
    #3 _M_invoke<0> /usr/include/c++/13/bits/std_thread.h:292 (racy_tsan+0x1340)
    #4 operator() /usr/include/c++/13/bits/std_thread.h:299 (racy_tsan+0x1340)
    #5 _M_run /usr/include/c++/13/bits/std_thread.h:244 (racy_tsan+0x1340)
    #6 <null> <null> (libstdc++.so.6+0xecdb3) (BuildId: 753c6c8608b61d4e67be8f0c890e03e0aa046b8b)

  Previous write of size 8 at 0x7fffffffe4f8 by thread T1:
    #0 operator() /home/anurag/progressive-learning/src/rust/rust07_send_sync/demo/racy.cpp:10 (racy_tsan+0x134f) (BuildId: 3705380a1190e5d498beb9a0e51786216ae4d809)
    #1 __invoke_impl<void, main()::<lambda()> > /usr/include/c++/13/bits/invoke.h:61 (racy_tsan+0x134f)
    #2 __invoke<main()::<lambda()> > /usr/include/c++/13/bits/invoke.h:96 (racy_tsan+0x134f)
    #3 _M_invoke<0> /usr/include/c++/13/bits/std_thread.h:292 (racy_tsan+0x134f)
    #4 operator() /usr/include/c++/13/bits/std_thread.h:299 (racy_tsan+0x134f)
    #5 _M_run /usr/include/c++/13/bits/std_thread.h:244 (racy_tsan+0x134f)
    #6 <null> <null> (libstdc++.so.6+0xecdb3) (BuildId: 753c6c8608b61d4e67be8f0c890e03e0aa046b8b)

  Location is stack of main thread.

  Location is global '<null>' at 0x000000000000 ([stack]+0x204f8)
```

---

## racy.rs: the same program in Rust

It does not compile; rustc reports four errors.

```rust racy.rs
// racy.rs: the same program in Rust. It does not compile.
use std::thread;

fn main() {
    let mut counter = 0u64;
    let a = thread::spawn(|| {
        for _ in 0..1_000_000 {
            counter += 1;
        }
    });
    let b = thread::spawn(|| {
        for _ in 0..1_000_000 {
            counter += 1;
        }
    });
    a.join().unwrap();
    b.join().unwrap();
    println!("counter = {counter}");
}
```

```sh
rustc --edition 2021 racy.rs
```

```output
$ rustc --edition 2021 racy.rs
error[E0373]: closure may outlive the current function, but it borrows `counter`, which is owned by the current function
  --> racy.rs:6:27
   |
6  |     let a = thread::spawn(|| {
   |                           ^^ may outlive borrowed value `counter`
7  |         for _ in 0..1_000_000 {
8  |             counter += 1;
   |             ------- `counter` is borrowed here
   |
note: function requires argument type to outlive `'static`
  --> racy.rs:6:13
   |
6  |       let a = thread::spawn(|| {
   |  _____________^
7  | |         for _ in 0..1_000_000 {
8  | |             counter += 1;
9  | |         }
10 | |     });
   | |______^
help: to force the closure to take ownership of `counter` (and any other referenced variables), use the `move` keyword
   |
6  |     let a = thread::spawn(move || {
   |                           ++++

error[E0499]: cannot borrow `counter` as mutable more than once at a time
  --> racy.rs:11:27
   |
6  |       let a = thread::spawn(|| {
   |               -             -- first mutable borrow occurs here
   |  _____________|
   | |
7  | |         for _ in 0..1_000_000 {
8  | |             counter += 1;
   | |             ------- first borrow occurs due to use of `counter` in closure
9  | |         }
10 | |     });
   | |______- argument requires that `counter` is borrowed for `'static`
11 |       let b = thread::spawn(|| {
   |                             ^^ second mutable borrow occurs here
12 |           for _ in 0..1_000_000 {
13 |               counter += 1;
   |               ------- second borrow occurs due to use of `counter` in closure

error[E0373]: closure may outlive the current function, but it borrows `counter`, which is owned by the current function
  --> racy.rs:11:27
   |
11 |     let b = thread::spawn(|| {
   |                           ^^ may outlive borrowed value `counter`
12 |         for _ in 0..1_000_000 {
13 |             counter += 1;
   |             ------- `counter` is borrowed here
   |
note: function requires argument type to outlive `'static`
  --> racy.rs:11:13
   |
11 |       let b = thread::spawn(|| {
   |  _____________^
12 | |         for _ in 0..1_000_000 {
13 | |             counter += 1;
14 | |         }
15 | |     });
   | |______^
help: to force the closure to take ownership of `counter` (and any other referenced variables), use the `move` keyword
   |
11 |     let b = thread::spawn(move || {
   |                           ++++

error[E0502]: cannot borrow `counter` as immutable because it is also borrowed as mutable
  --> racy.rs:18:25
   |
6  |       let a = thread::spawn(|| {
   |               -             -- mutable borrow occurs here
   |  _____________|
   | |
7  | |         for _ in 0..1_000_000 {
8  | |             counter += 1;
   | |             ------- first borrow occurs due to use of `counter` in closure
9  | |         }
10 | |     });
   | |______- argument requires that `counter` is borrowed for `'static`
...
18 |       println!("counter = {counter}");
   |                           ^^^^^^^^^ immutable borrow occurs here
   |
   = note: this error originates in the macro `$crate::format_args_nl` which comes from the expansion of the macro `println` (in Nightly builds, run with -Z macro-backtrace for more info)

error: aborting due to 4 previous errors

Some errors have detailed explanations: E0373, E0499, E0502.
For more information about an error, try `rustc --explain E0373`.
```

- E0373: `thread::spawn` needs a `'static` closure, but it borrows `counter` from main's frame.
- E0499: two closures want `&mut counter` at once (aliasing XOR mutability).

---

## scoped.rs: scoped threads

`thread::scope` joins every thread before it returns, so borrowing locals is fine. The two `&mut` borrows are still rejected.

```rust scoped.rs
// scoped.rs: scoped threads may borrow from main, so the lifetime problem is gone.
// But two threads still want `&mut counter` at once: still no compile.
use std::thread;

fn main() {
    let mut counter = 0u64;
    thread::scope(|s| {
        s.spawn(|| {
            for _ in 0..1_000_000 {
                counter += 1;
            }
        });
        s.spawn(|| {
            for _ in 0..1_000_000 {
                counter += 1;
            }
        });
    });
    println!("counter = {counter}");
}
```

```sh
rustc --edition 2021 scoped.rs
```

```output
$ rustc --edition 2021 scoped.rs
error[E0499]: cannot borrow `counter` as mutable more than once at a time
  --> scoped.rs:13:17
   |
7  |       thread::scope(|s| {
   |                      - has type `&'1 Scope<'1, '_>`
8  |           s.spawn(|| {
   |           -       -- first mutable borrow occurs here
   |  _________|
   | |
9  | |             for _ in 0..1_000_000 {
10 | |                 counter += 1;
   | |                 ------- first borrow occurs due to use of `counter` in closure
11 | |             }
12 | |         });
   | |__________- argument requires that `counter` is borrowed for `'1`
13 |           s.spawn(|| {
   |                   ^^ second mutable borrow occurs here
14 |               for _ in 0..1_000_000 {
15 |                   counter += 1;
   |                   ------- second borrow occurs due to use of `counter` in closure

error: aborting due to previous error

For more information about this error, try `rustc --explain E0499`.
```

---

## cell.rs: Cell is not Sync

Interior mutability through `&Cell`, shared by two threads.

```rust cell.rs
// cell.rs: "fine, use interior mutability": Cell lets a shared & reference mutate.
// Cell is not Sync, so &Cell cannot be shared between threads: no compile.
use std::cell::Cell;
use std::thread;

fn main() {
    let counter = Cell::new(0u64);
    thread::scope(|s| {
        for _ in 0..2 {
            s.spawn(|| {
                for _ in 0..1_000_000 {
                    counter.set(counter.get() + 1);
                }
            });
        }
    });
    println!("counter = {}", counter.get());
}
```

```sh
rustc --edition 2021 cell.rs
```

```output
$ rustc --edition 2021 cell.rs
error[E0277]: `Cell<u64>` cannot be shared between threads safely
  --> cell.rs:10:21
   |
10 |               s.spawn(|| {
   |  _______________-----_^
   | |               |
   | |               required by a bound introduced by this call
11 | |                 for _ in 0..1_000_000 {
12 | |                     counter.set(counter.get() + 1);
13 | |                 }
14 | |             });
   | |_____________^ `Cell<u64>` cannot be shared between threads safely
   |
   = help: the trait `Sync` is not implemented for `Cell<u64>`
   = note: if you want to do aliasing and mutation between multiple threads, use `std::sync::RwLock` or `std::sync::atomic::AtomicU64` instead
   = note: required for `&Cell<u64>` to implement `Send`
note: required because it's used within this closure
  --> cell.rs:10:21
   |
10 |             s.spawn(|| {
   |                     ^^
note: required by a bound in `Scope::<'scope, 'env>::spawn`
  --> /build/rustc-Sfhptz/rustc-1.75.0+dfsg0ubuntu1/library/std/src/thread/scoped.rs:189:5

error: aborting due to previous error

For more information about this error, try `rustc --explain E0277`.
```

- `&T` is `Send` only if `T` is `Sync` (`unsafe impl<T: Sync + ?Sized> Send for &T {}` in core's marker.rs).
- `Cell` and `RefCell` are `!Sync`: their accesses are plain, unsynchronised loads and stores.

---

## rc.rs: Rc is not Send

`thread::spawn` requires `F: Send + 'static` and `T: Send + 'static`.

```rust rc.rs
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
```

```sh
rustc --edition 2021 rc.rs
```

```output
$ rustc --edition 2021 rc.rs
error[E0277]: `Rc<Mutex<u64>>` cannot be sent between threads safely
  --> rc.rs:10:27
   |
10 |       let t = thread::spawn(move || {
   |               ------------- ^------
   |               |             |
   |  _____________|_____________within this `{closure@rc.rs:10:27: 10:34}`
   | |             |
   | |             required by a bound introduced by this call
11 | |         *c.lock().unwrap() += 1;
12 | |     });
   | |_____^ `Rc<Mutex<u64>>` cannot be sent between threads safely
   |
   = help: within `{closure@rc.rs:10:27: 10:34}`, the trait `Send` is not implemented for `Rc<Mutex<u64>>`
note: required because it's used within this closure
  --> rc.rs:10:27
   |
10 |     let t = thread::spawn(move || {
   |                           ^^^^^^^
note: required by a bound in `spawn`
  --> /build/rustc-Sfhptz/rustc-1.75.0+dfsg0ubuntu1/library/std/src/thread/mod.rs:682:1

error: aborting due to previous error

For more information about this error, try `rustc --explain E0277`.
```

- Rc's reference count is a plain integer; `Arc` uses an atomic one.
- `Arc<T>` is Send and Sync only if `T: Send + Sync`, so `Arc<Cell<u64>>` is still rejected.

---

## guard.rs: a MutexGuard stays on its thread



```rust guard.rs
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
```

```sh
rustc --edition 2021 guard.rs
```

```output
$ rustc --edition 2021 guard.rs
error[E0277]: `MutexGuard<'_, u64>` cannot be sent between threads safely
  --> guard.rs:10:17
   |
10 |           s.spawn(move || {
   |             ----- ^------
   |             |     |
   |  ___________|_____within this `{closure@guard.rs:10:17: 10:24}`
   | |           |
   | |           required by a bound introduced by this call
11 | |             println!("value = {}", *g);
12 | |         });
   | |_________^ `MutexGuard<'_, u64>` cannot be sent between threads safely
   |
   = help: within `{closure@guard.rs:10:17: 10:24}`, the trait `Send` is not implemented for `MutexGuard<'_, u64>`
note: required because it's used within this closure
  --> guard.rs:10:17
   |
10 |         s.spawn(move || {
   |                 ^^^^^^^
note: required by a bound in `Scope::<'scope, 'env>::spawn`
  --> /build/rustc-Sfhptz/rustc-1.75.0+dfsg0ubuntu1/library/std/src/thread/scoped.rs:189:5

error: aborting due to previous error

For more information about this error, try `rustc --explain E0277`.
```

- std (1.75): `impl<T: ?Sized> !Send for MutexGuard<'_, T> {}`; the guard is still `Sync` when `T: Sync`.

---

## traits.rs: asking the compiler

Each call with a `T: Send` or `T: Sync` bound compiles only if the bound holds; the rejected ones are commented out.

```rust traits.rs
// traits.rs: ask the compiler which types are Send and Sync.
// A function with a `T: Send` bound only compiles for Send types, so each line
// below that compiles is a proof. The commented-out lines are the ones it rejects.
use std::cell::{Cell, RefCell};
use std::sync::atomic::AtomicU64;
use std::sync::{Arc, Mutex, MutexGuard};

fn is_send<T: Send>() {}
fn is_sync<T: Sync>() {}

fn main() {
    is_send::<u64>();            is_sync::<u64>();
    is_send::<String>();         is_sync::<String>();
    is_send::<Arc<u64>>();       is_sync::<Arc<u64>>();
    is_send::<Mutex<u64>>();     is_sync::<Mutex<u64>>();
    is_send::<AtomicU64>();      is_sync::<AtomicU64>();
    is_send::<Cell<u64>>();      // is_sync::<Cell<u64>>();     Cell: Send, not Sync
    is_send::<RefCell<u64>>();   // is_sync::<RefCell<u64>>();  RefCell: Send, not Sync
    is_send::<Mutex<Cell<u64>>>(); is_sync::<Mutex<Cell<u64>>>(); // Mutex makes it Sync
    is_sync::<MutexGuard<u64>>(); // is_send::<MutexGuard<u64>>(); Sync, not Send
    // is_send::<std::rc::Rc<u64>>();  is_sync::<std::rc::Rc<u64>>();  Rc: neither
    // is_send::<Arc<Cell<u64>>>();  Arc<T> is Send only if T is Send + Sync
    println!("every bound above holds");
}
```

```sh
rustc --edition 2021 traits.rs
./traits
```

```output
$ ./traits
every bound above holds
```

---

## fixed.rs: three correct versions (and a baseline)

`Arc<Mutex<u64>>`, `AtomicU64` with scoped threads, an `mpsc` channel, and per-thread sums with `black_box` so the loop is not folded away.

```rust fixed.rs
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
```

---

## fixed.rs: timed

Two threads; measured on a small VPS with 2 vCPUs. Times vary between runs.

```sh
rustc --edition 2021 -O fixed.rs
./fixed
./fixed
./fixed 10000000
```

```output
$ ./fixed
Arc<Mutex<u64>>    counter = 2000000      80.53 ms
AtomicU64 + scope  counter = 2000000      26.03 ms
mpsc channel       counter = 2000000       6.71 ms
per-thread sums    counter = 2000000       3.40 ms

$ ./fixed
Arc<Mutex<u64>>    counter = 2000000     118.39 ms
AtomicU64 + scope  counter = 2000000      41.23 ms
mpsc channel       counter = 2000000       3.40 ms
per-thread sums    counter = 2000000       2.86 ms

$ ./fixed 10000000
Arc<Mutex<u64>>    counter = 20000000    1074.55 ms
AtomicU64 + scope  counter = 20000000     374.07 ms
mpsc channel       counter = 20000000      28.99 ms
per-thread sums    counter = 20000000      33.48 ms
```

- Mutex slowest, the atomic about 3x faster, local counting fastest: two cores fighting over one cache line costs the most.
- The fastest synchronisation is the one you do not need.

---

## poison.rs: a poisoned Mutex

A thread panics while holding the lock; the next `lock()` returns `Err`.

```rust poison.rs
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
```

```sh
rustc --edition 2021 poison.rs
./poison
```

```output
$ ./poison
thread '<unnamed>' panicked at poison.rs:12:9:
oops, halfway through an update
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
thread result: is_err = true
lock() = Err: poisoned lock: another task failed inside
data is still there: [1, 2, 3, 4]
```

- `into_inner()` on the `PoisonError` still gives you the data, if you decide it is consistent.

---

## Cheat sheet



- **Send**: a value may move to another thread. **Sync**: a `&T` may be shared; `&T: Send` iff `T: Sync`.
- Auto traits: a struct gets them if all its fields have them. Opting in by hand is `unsafe impl`.
- `!Sync`: `Cell`, `RefCell`. Neither: `Rc`, raw pointers. `MutexGuard`: Sync but not Send.
- `Mutex<T>`: Send and Sync if `T: Send`. `Arc<T>`: Send and Sync if `T: Send + Sync`.
- `thread::spawn` needs `Send + 'static`; `thread::scope` (1.63+) lets threads borrow locals.
- Counters: an atomic beats a mutex; per-thread work plus one combine beats both.
- Rust prevents data races, not deadlocks or logic races.

Next: **rust08_unsafe_ffi**, unsafe Rust and calling C from Rust.
