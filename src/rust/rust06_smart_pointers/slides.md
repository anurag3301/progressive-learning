<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

**rustc** (no Cargo project needed, std only) and **valgrind** for the leak check. These outputs are from rustc 1.75.0 on Ubuntu 24.04, on a small VPS (x86-64):

```sh
rustc --version
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

Seven small files: `boxes.rs`, `rc.rs`, `refcell.rs`, `arc.rs`, `tree.rs`, `cycle.rs`, and two that fail to compile on purpose.

---

## Box: one owner, on the heap

```rust boxes.rs
// boxes.rs: Box puts a value on the heap; sizes of the smart pointers.
use std::cell::{Cell, RefCell};
use std::mem::size_of;
use std::rc::{Rc, Weak};
use std::sync::Arc;

trait Shape {
    fn area(&self) -> f64;
}
struct Square(f64);
impl Shape for Square {
    fn area(&self) -> f64 {
        self.0 * self.0
    }
}

// A recursive type needs indirection: without Box its size would be infinite.
#[derive(Debug)]
enum List {
    Cons(i32, Box<List>),
    Nil,
}
use List::{Cons, Nil};

fn main() {
    let on_stack = 7;
    let b = Box::new(7);
    println!("stack i32 at {:p}, boxed i32 at {:p}", &on_stack, &*b);

    let list = Cons(1, Box::new(Cons(2, Box::new(Cons(3, Box::new(Nil))))));
    println!("{:?}", list);

    let s: Box<dyn Shape> = Box::new(Square(3.0));
    println!("area through Box<dyn Shape>: {}", s.area());

    println!("size_of (bytes, x86-64):");
    println!("  &i32               {}", size_of::<&i32>());
    println!("  Box<i32>           {}", size_of::<Box<i32>>());
    println!("  Option<Box<i32>>   {}", size_of::<Option<Box<i32>>>());
    println!("  Box<[i32]>         {}", size_of::<Box<[i32]>>());
    println!("  Box<dyn Shape>     {}", size_of::<Box<dyn Shape>>());
    println!("  Rc<i32>            {}", size_of::<Rc<i32>>());
    println!("  Weak<i32>          {}", size_of::<Weak<i32>>());
    println!("  Arc<i32>           {}", size_of::<Arc<i32>>());
    println!("  Cell<i32>          {}", size_of::<Cell<i32>>());
    println!("  RefCell<i32>       {}", size_of::<RefCell<i32>>());
    println!("  List               {}", size_of::<List>());
}
```

---

## Box and the sizes

```sh
rustc -O --edition 2021 boxes.rs -o boxes
./boxes
```

```output
stack i32 at 0x7ffc5f1cccec, boxed i32 at 0x60e353c1eba0
Cons(1, Cons(2, Cons(3, Nil)))
area through Box<dyn Shape>: 9
size_of (bytes, x86-64):
  &i32               8
  Box<i32>           8
  Option<Box<i32>>   8
  Box<[i32]>         16
  Box<dyn Shape>     16
  Rc<i32>            8
  Weak<i32>          8
  Arc<i32>           8
  Cell<i32>          4
  RefCell<i32>       16
  List               16
```

- The boxed `i32` lives on the heap, far from the stack address (addresses change every run).
- `Box`, `Rc`, `Arc`, `Weak` are one pointer; `Option<Box<T>>` uses null for `None`.
- `Box<[i32]>` and `Box<dyn Shape>` are fat pointers (pointer + length, pointer + vtable).
- `RefCell<i32>` is 16 bytes: an `isize` borrow flag next to the value, plus padding.

---

## Rc: shared ownership

```rust rc.rs
// rc.rs: shared ownership with Rc, and the counts it keeps.
use std::rc::Rc;

struct Config {
    name: String,
}
impl Drop for Config {
    fn drop(&mut self) {
        println!("drop Config {}", self.name);
    }
}

fn main() {
    let a = Rc::new(Config { name: "prod".to_string() });
    println!("after new:    strong = {}", Rc::strong_count(&a));
    let b = Rc::clone(&a); // copies a pointer, bumps the count; no deep copy
    println!("after clone:  strong = {}, same box: {}", Rc::strong_count(&a), Rc::ptr_eq(&a, &b));
    {
        let c = Rc::clone(&a);
        println!("in a block:   strong = {}, name = {}", Rc::strong_count(&c), c.name);
    }
    println!("block ended:  strong = {}", Rc::strong_count(&a));
    drop(a);
    println!("dropped a:    strong = {}", Rc::strong_count(&b));
    drop(b);
    println!("end of main");
}
```

```sh
rustc -O --edition 2021 rc.rs -o rc
./rc
```

```output
after new:    strong = 1
after clone:  strong = 2, same box: true
in a block:   strong = 3, name = prod
block ended:  strong = 2
dropped a:    strong = 1
drop Config prod
end of main
```

- `Rc::clone` copies the pointer and bumps the strong count; the value is dropped when the last owner goes.
- In std 1.75 the heap block is `RcBox { strong: Cell<usize>, weak: Cell<usize>, value: T }`: one allocation.

---

## Rc cannot mutate

```rust rc_mut_err.rs
// rc_mut_err.rs: does not compile on purpose. Rc gives shared (&) access only.
use std::rc::Rc;

fn main() {
    let a = Rc::new(vec![1, 2, 3]);
    let b = Rc::clone(&a);
    b.push(4);
    println!("{:?}", a);
}
```

```sh
rustc --edition 2021 rc_mut_err.rs
```

```output
error[E0596]: cannot borrow data in an `Rc` as mutable
 --> rc_mut_err.rs:7:5
  |
7 |     b.push(4);
  |     ^ cannot borrow as mutable
  |
  = help: trait `DerefMut` is required to modify through a dereference, but it is not implemented for `Rc<Vec<i32>>`

error: aborting due to previous error

For more information about this error, try `rustc --explain E0596`.
```

- `Rc` implements `Deref` (shared access) but not `DerefMut`: two owners must not get `&mut`.

---

## Cell and RefCell

```rust refcell.rs
// refcell.rs: interior mutability. Cell for Copy values, RefCell with
// borrow rules checked at run time.
use std::cell::{Cell, RefCell};
use std::rc::Rc;

fn main() {
    // Cell: get and set through a shared reference; no references into it.
    let hits = Cell::new(0);
    let r1 = &hits;
    let r2 = &hits;
    r1.set(r1.get() + 1);
    r2.set(r2.get() + 1);
    println!("Cell after two shared bumps: {}", hits.get());

    // Rc<RefCell<T>>: shared ownership plus mutation.
    let log = Rc::new(RefCell::new(Vec::new()));
    let writer = Rc::clone(&log);
    writer.borrow_mut().push("started");
    writer.borrow_mut().push("connected");
    println!("log = {:?}", log.borrow());

    // The rules are the same as the borrow checker's, checked when the program runs.
    let r = log.borrow();
    println!("while borrowed: try_borrow_mut is_err = {}", log.try_borrow_mut().is_err());
    println!("a second shared borrow is fine: len = {}", log.borrow().len());
    drop(r);
    println!("after drop:     try_borrow_mut is_err = {}", log.try_borrow_mut().is_err());

    // Break the rule with borrow_mut and the program panics.
    let first = log.borrow();
    println!("first entry: {}", first[0]);
    log.borrow_mut().push("oops"); // panics: `first` is still alive
    println!("never printed");
}
```

---

## RefCell at run time

```sh
rustc -O --edition 2021 refcell.rs -o refcell
./refcell; echo exit status $?
```

```output
Cell after two shared bumps: 2
log = ["started", "connected"]
while borrowed: try_borrow_mut is_err = true
a second shared borrow is fine: len = 2
after drop:     try_borrow_mut is_err = false
first entry: started
thread 'main' panicked at refcell.rs:32:9:
already borrowed: BorrowMutError
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
exit status 101
```

- `Cell`: `get`/`set` through `&`, no references into it, no run-time cost.
- `RefCell`: the borrow rules, checked when the program runs. `try_borrow_mut` reports a conflict; `borrow_mut` panics (exit status 101).

---

## Rc is not Send

```rust rc_thread_err.rs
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
```

```sh
rustc --edition 2021 rc_thread_err.rs
```

```output
error[E0277]: `Rc<i32>` cannot be sent between threads safely
 --> rc_thread_err.rs:9:27
  |
9 |     let h = thread::spawn(move || println!("{}", d));
  |             ------------- -------^^^^^^^^^^^^^^^^^^
  |             |             |
  |             |             `Rc<i32>` cannot be sent between threads safely
  |             |             within this `{closure@rc_thread_err.rs:9:27: 9:34}`
  |             required by a bound introduced by this call
  |
  = help: within `{closure@rc_thread_err.rs:9:27: 9:34}`, the trait `Send` is not implemented for `Rc<i32>`
note: required because it's used within this closure
 --> rc_thread_err.rs:9:27
  |
9 |     let h = thread::spawn(move || println!("{}", d));
  |                           ^^^^^^^
note: required by a bound in `spawn`
 --> /build/rustc-Sfhptz/rustc-1.75.0+dfsg0ubuntu1/library/std/src/thread/mod.rs:682:1

error: aborting due to previous error

For more information about this error, try `rustc --explain E0277`.
```

- Rc's counts are plain integers, so std declares `impl !Send for Rc`. The race becomes a compile error.

---

## Arc plus Mutex

```rust arc.rs
// arc.rs: Arc shares across threads (atomic counts); Mutex adds mutation.
use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let total = Arc::new(Mutex::new(0u64));
    let mut handles = Vec::new();
    for t in 0..4 {
        let total = Arc::clone(&total);
        handles.push(thread::spawn(move || {
            for _ in 0..100_000 {
                *total.lock().unwrap() += 1;
            }
            t
        }));
    }
    println!("strong count right after spawning: {}", Arc::strong_count(&total));
    for h in handles {
        h.join().unwrap();
    }
    println!("after join: strong = {}, total = {}", Arc::strong_count(&total), *total.lock().unwrap());
}
```

```sh
rustc -O --edition 2021 arc.rs -o arc
./arc
```

```output
strong count right after spawning: 5
after join: strong = 1, total = 400000
```

- `Arc` keeps its counts in `AtomicUsize`; `Mutex` adds mutation, one writer at a time.
- The count right after spawning depends on timing (5 here: main plus four threads).

---

## A tree with Weak parent links

```rust tree.rs
// tree.rs: a tree whose children are owned (Rc) and whose parent links are
// not (Weak), so dropping the root frees everything.
use std::cell::RefCell;
use std::rc::{Rc, Weak};

struct Node {
    name: String,
    parent: RefCell<Weak<Node>>,
    children: RefCell<Vec<Rc<Node>>>,
}

impl Node {
    fn new(name: &str) -> Rc<Node> {
        Rc::new(Node {
            name: name.to_string(),
            parent: RefCell::new(Weak::new()),
            children: RefCell::new(Vec::new()),
        })
    }
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("drop {}", self.name);
    }
}

fn add_child(parent: &Rc<Node>, child: &Rc<Node>) {
    *child.parent.borrow_mut() = Rc::downgrade(parent); // weak link up
    parent.children.borrow_mut().push(Rc::clone(child)); // strong link down
}

fn path(node: &Rc<Node>) -> String {
    let mut parts = vec![node.name.clone()];
    let mut cur = node.parent.borrow().upgrade(); // Option<Rc<Node>>
    while let Some(p) = cur {
        parts.push(p.name.clone());
        cur = p.parent.borrow().upgrade();
    }
    parts.reverse();
    parts.join("/")
}

fn counts(n: &Rc<Node>) -> String {
    format!("{}: strong {}, weak {}", n.name, Rc::strong_count(n), Rc::weak_count(n))
}

fn main() {
    let root = Node::new("root");
    let etc = Node::new("etc");
    let conf = Node::new("app.conf");
    add_child(&root, &etc);
    add_child(&etc, &conf);

    println!("{}", counts(&root));
    println!("{}", counts(&etc));
    println!("{}", counts(&conf));
    println!("path of conf: {}", path(&conf));

    let leaf = Rc::clone(&conf); // keep one leaf alive past the tree
    drop(conf);
    drop(etc);
    println!("-- dropping root");
    drop(root);
    println!("-- root is gone; leaf still alive: {}", leaf.name);
    println!("leaf's parent upgrade: {:?}", leaf.parent.borrow().upgrade().map(|p| p.name.clone()));
    println!("-- end of main");
}
```

---

## The tree, run

```sh
rustc -O --edition 2021 tree.rs -o tree
./tree
```

```output
root: strong 1, weak 1
etc: strong 2, weak 1
app.conf: strong 2, weak 0
path of conf: root/etc/app.conf
-- dropping root
drop root
drop etc
-- root is gone; leaf still alive: app.conf
leaf's parent upgrade: None
-- end of main
drop app.conf
```

- Weak counts come from the children's parent links; strong counts from variables and children lists.
- Dropping `root` drops `etc` too. The leaf survives because we hold it; its `upgrade()` now gives `None`.

---

## The leak: a strong parent link

```rust cycle.rs
// cycle.rs: the same tree with a strong (Rc) parent link. Parent and child
// keep each other alive, so neither is ever dropped: a leak, in safe Rust.
use std::cell::RefCell;
use std::rc::Rc;

struct Node {
    name: String,
    parent: RefCell<Option<Rc<Node>>>,
    children: RefCell<Vec<Rc<Node>>>,
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("drop {}", self.name);
    }
}

fn node(name: &str) -> Rc<Node> {
    Rc::new(Node { name: name.to_string(), parent: RefCell::new(None), children: RefCell::new(Vec::new()) })
}

fn main() {
    let root = node("root");
    let etc = node("etc");
    *etc.parent.borrow_mut() = Some(Rc::clone(&root)); // strong link up: a cycle
    root.children.borrow_mut().push(Rc::clone(&etc));
    println!("root strong {}, etc strong {}", Rc::strong_count(&root), Rc::strong_count(&etc));
    drop(etc);
    println!("-- dropping root");
    drop(root);
    println!("-- end of main (no drop lines above: both nodes leaked)");
}
```

```sh
rustc -O --edition 2021 cycle.rs -o cycle
./cycle
valgrind --leak-check=full ./cycle 2>&1 | grep -E 'definitely|indirectly|ERROR SUMMARY' | sed 's/^==[0-9]*== //'
valgrind --leak-check=full ./tree 2>&1 | grep -E 'in use at exit|ERROR SUMMARY' | sed 's/^==[0-9]*== //'
```

```output
root strong 2, etc strong 2
-- dropping root
-- end of main (no drop lines above: both nodes leaked)
```
```output
215 (88 direct, 127 indirect) bytes in 1 blocks are definitely lost in loss record 5 of 5
   definitely lost: 88 bytes in 1 blocks
   indirectly lost: 127 bytes in 4 blocks
ERROR SUMMARY: 1 errors from 1 contexts (suppressed: 0 from 0)
```
```output
    in use at exit: 0 bytes in 0 blocks
ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
```

- No `drop` lines: each node keeps the other alive. It compiles without a warning; leaks are not undefined behaviour.
- The Weak version frees everything: 0 bytes in use at exit.

---

## Cheat sheet

- `Box<T>`: one owner on the heap; recursive types, trait objects. Like `unique_ptr`.
- `Rc<T>`: shared ownership on one thread; `Rc::clone(&x)` bumps a count. Not `Send`.
- `Arc<T>`: the same with atomic counts, for threads.
- `Weak<T>`: `Rc::downgrade`, then `upgrade()` gives `Option<Rc<T>>`. For parent links and caches.
- `Cell<T>`: get/set for `Copy` values. `RefCell<T>`: run-time checked borrows, panics on conflict.
- Across threads: `Arc<Mutex<T>>`, `RwLock`, or atomics.
- Strong cycles leak; break them with `Weak`.

Next: **rust07_send_sync**, fearless concurrency.
