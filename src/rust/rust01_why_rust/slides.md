<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` and `g++`, plus `strace` for two slides. These outputs are from **rustc 1.75** and **g++ 13.3** on Ubuntu 24.04. No Cargo project is needed: every program is a single file built with `rustc` directly.

```sh
g++ --version | head -1
rustc --version
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

Put all files from the next slides in one folder. Some commands fail to compile **on purpose**; the error is the point of the slide.

---

## An RAII file handle in C++

Move-only, with a `-1` sentinel for the moved-from state. `main` has a use-after-move on purpose.

```cpp handle.cpp
// rust01: an RAII file handle in C++ (move-only, like cpp05/cpp06).
#include <fcntl.h>
#include <unistd.h>
#include <cstdio>
#include <cstring>
#include <utility>

class FileHandle {
    int fd_ = -1;
    const char* name_;
public:
    FileHandle(const char* path, const char* name)
        : fd_(::open(path, O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644)), name_(name) {
        std::printf("open  %s -> fd %d\n", name_, fd_);
    }
    FileHandle(FileHandle&& o) noexcept : fd_(std::exchange(o.fd_, -1)), name_(o.name_) {}
    FileHandle(const FileHandle&) = delete;
    FileHandle& operator=(const FileHandle&) = delete;
    ~FileHandle() {
        std::printf("close %s (fd %d)\n", name_, fd_);
        if (fd_ != -1) ::close(fd_);
    }
    void write(const char* s) {
        ssize_t n = ::write(fd_, s, std::strlen(s));
        std::printf("write %s: %zd%s\n", name_, n, n < 0 ? " (failed)" : "");
    }
};

void consume(FileHandle h) { h.write("consumed\n"); }

int main() {
    FileHandle a("/tmp/rust01_a.txt", "a");
    a.write("hello\n");
    FileHandle b = std::move(a);
    a.write("oops\n");              // use after move: compiles, fails at run time
    consume(std::move(b));
    std::puts("end of main");
}
```

---

## C++: compiles cleanly, fails at run time

```sh
g++ -std=c++20 -O2 -Wall -Wextra handle.cpp -o handle_cpp && ./handle_cpp
strace -e trace=openat,write,close -o trace_cpp.txt ./handle_cpp >/dev/null
sed -n '/rust01_a/,$p' trace_cpp.txt | grep -v 'write(1'
```

```output
open  a -> fd 3
write a: 6
write a: -1 (failed)
write a: 9
close a (fd 3)
end of main
close a (fd -1)
close a (fd -1)
openat(AT_FDCWD, "/tmp/rust01_a.txt", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0644) = 3
write(3, "hello\n", 6)                  = 6
write(-1, "oops\n", 5)                  = -1 EBADF (Bad file descriptor)
write(3, "consumed\n", 9)               = 9
close(3)                                = 0
+++ exited with 0 +++
```

- no warning from `-Wall -Wextra`; the write through moved-from `a` returns `-1`
- strace shows the kernel's answer: `write(-1, ...)` gives `EBADF`
- `close(3)` happens once, at the end of `consume`; the two moved-from objects still run their destructors (`fd -1`)

---

## The same handle in Rust

No move constructor, no deleted copy, no sentinel. `Drop` is the destructor; the `file` field closes the descriptor after it.

```rust handle.rs
// rust01: the same file handle in Rust. Build with --cfg oops to see the
// use-after-move line rejected by the compiler.
use std::fs::File;
use std::io::Write;
use std::os::fd::AsRawFd;

struct FileHandle {
    file: File,
    name: &'static str,
}

impl FileHandle {
    fn create(path: &str, name: &'static str) -> FileHandle {
        let file = File::create(path).expect("create failed");
        println!("open  {} -> fd {}", name, file.as_raw_fd());
        FileHandle { file, name }
    }
    fn write(&mut self, s: &str) {
        let n = self.file.write(s.as_bytes()).expect("write failed");
        println!("write {}: {}", self.name, n);
    }
}

impl Drop for FileHandle {
    fn drop(&mut self) {
        // runs first; then the `file` field is dropped, which closes the fd
        println!("close {} (fd {})", self.name, self.file.as_raw_fd());
    }
}

fn consume(mut h: FileHandle) {
    h.write("consumed\n");
} // h is dropped here

fn main() {
    let mut a = FileHandle::create("/tmp/rust01_a.txt", "a");
    a.write("hello\n");
    let b = a; // move: `a` can no longer be used
    #[cfg(oops)]
    a.write("oops\n");
    consume(b); // move into the function
    println!("end of main");
}
```

---

## Rust: one close, no moved-from objects

```sh
rustc -O --edition 2021 handle.rs -o handle_rs && ./handle_rs
strace -e trace=openat,write,close -o trace_rs.txt ./handle_rs >/dev/null
sed -n '/rust01_a/,$p' trace_rs.txt
```

```output
open  a -> fd 3
write a: 6
write a: 9
close a (fd 3)
end of main
openat(AT_FDCWD, "/tmp/rust01_a.txt", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0666) = 3
write(1, "open  a -> fd 3\n", 16)       = 16
write(3, "hello\n", 6)                  = 6
write(1, "write a: 6\n", 11)            = 11
write(3, "consumed\n", 9)               = 9
write(1, "write a: 9\n", 11)            = 11
write(1, "close a (fd 3)\n", 15)        = 15
close(3)                                = 0
write(1, "end of main\n", 12)           = 12
+++ exited with 0 +++
```

- the handle is dropped at the end of `consume`, as in C++
- there is **no** second or third `close` line: nothing runs for the moved-from `a` and `b`
- strace: our `println!` in `drop` comes first, then `close(3)` from the `File` field
- `File::create` asked for `O_CLOEXEC` by default

---

## Use after move is a compile error

Switch on the `#[cfg(oops)]` line:

```sh
rustc -O --edition 2021 --cfg oops handle.rs -o handle_oops
```

```output
error[E0382]: borrow of moved value: `a`
  --> handle.rs:40:5
   |
36 |     let mut a = FileHandle::create("/tmp/rust01_a.txt", "a");
   |         ----- move occurs because `a` has type `FileHandle`, which does not implement the `Copy` trait
37 |     a.write("hello\n");
38 |     let b = a; // move: `a` can no longer be used
   |             - value moved here
39 |     #[cfg(oops)]
40 |     a.write("oops\n");
   |     ^ value borrowed here after move

error: aborting due to previous error

For more information about this error, try `rustc --explain E0382`.
```

- **E0382**, with three places: the declaration, the move, the use after the move
- it says why `a` moved: `FileHandle` does not implement `Copy`
- `rustc --explain E0382` prints a longer explanation

---

## Copy, Clone and move

```rust copy.rs
// rust01: move by default, Copy for plain values, Clone when you ask for it.
// Build with --cfg oops to use a moved String.
#[allow(dead_code)] // x and y are only printed via Debug
#[derive(Clone, Copy, Debug)]
struct Point {
    x: i32,
    y: i32,
}

fn main() {
    let n: i32 = 5;
    let m = n; // i32 is Copy: n is still usable
    println!("n={n} m={m}");

    let p = Point { x: 1, y: 2 };
    let q = p; // Point derives Copy: a bitwise copy
    println!("p={p:?} q={q:?}");

    let s = String::from("heap text");
    let t = s.clone(); // an explicit deep copy
    let u = s; // a move: s is gone
    #[cfg(oops)]
    println!("{s}");
    println!("t={t} u={u}");
}
```

```sh
rustc --edition 2021 copy.rs -o copy_rs && ./copy_rs
```

```output
n=5 m=5
p=Point { x: 1, y: 2 } q=Point { x: 1, y: 2 }
t=heap text u=heap text
```

- `i32` and a `Point` that derives `Copy` are copied bit for bit; both names stay usable
- `String` owns heap memory: `let u = s` moves it, `s.clone()` is the visible deep copy

---

## Using a moved String

```sh
rustc --edition 2021 --cfg oops copy.rs -o copy_oops
```

```output
error[E0382]: borrow of moved value: `s`
  --> copy.rs:23:15
   |
19 |     let s = String::from("heap text");
   |         - move occurs because `s` has type `String`, which does not implement the `Copy` trait
20 |     let t = s.clone(); // an explicit deep copy
21 |     let u = s; // a move: s is gone
   |             - value moved here
22 |     #[cfg(oops)]
23 |     println!("{s}");
   |               ^^^ value borrowed here after move
   |
   = note: this error originates in the macro `$crate::format_args_nl` which comes from the expansion of the macro `println` (in Nightly builds, run with -Z macro-backtrace for more info)
help: consider cloning the value if the performance cost is acceptable
   |
21 |     let u = s.clone(); // a move: s is gone
   |              ++++++++

error: aborting due to previous error

For more information about this error, try `rustc --explain E0382`.
```

- the same **E0382**, this time for `String`
- rustc suggests `.clone()` "if the performance cost is acceptable": in Rust the expensive operation is the explicit one

---

## Drop order: Rust

```rust droporder.rs
// rust01: drop order. Locals: reverse order of declaration (like C++).
// Struct fields: declaration order (C++ destroys members in reverse).
struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("drop {}", self.0);
    }
}

#[allow(dead_code)] // the fields are never read, only dropped
struct Pair {
    first: Noisy,
    second: Noisy,
}

fn main() {
    let _x = Noisy("local x");
    let _y = Noisy("local y");
    let _p = Pair { first: Noisy("field first"), second: Noisy("field second") };
    let z = Noisy("local z");
    drop(z); // std::mem::drop: ends z's life early
    println!("end of main");
}
```

```sh
rustc --edition 2021 droporder.rs -o droporder_rs && ./droporder_rs
```

```output
drop local z
end of main
drop field first
drop field second
drop local y
drop local x
```

- `drop(z)` (`std::mem::drop`) ends `z`'s life early: a generic function that takes its argument by value and does nothing
- locals drop in **reverse** declaration order: `p`, `y`, `x`
- the fields of `p` drop in **declaration** order: `first`, then `second`

---

## Drop order: C++

```cpp droporder.cpp
// rust01: the same drop-order program in C++, for comparison.
#include <cstdio>

struct Noisy {
    const char* s;
    ~Noisy() { std::printf("destroy %s\n", s); }
};

struct Pair {
    Noisy first;
    Noisy second;
};

int main() {
    Noisy x{"local x"};
    Noisy y{"local y"};
    Pair p{{"field first"}, {"field second"}};
    std::puts("end of main");
}
```

```sh
g++ -std=c++20 -O2 -Wall droporder.cpp -o droporder_cpp && ./droporder_cpp
```

```output
end of main
destroy field second
destroy field first
destroy local y
destroy local x
```

Locals: same as Rust. Members: **reverse** order, `second` before `first`. It matters when one field depends on another.

---

## You cannot call drop() yourself

```rust dropcall.rs
// rust01: calling the drop method by hand is rejected. This file does NOT compile, on purpose.
struct Noisy;

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("drop");
    }
}

fn main() {
    let n = Noisy;
    n.drop(); // C++ lets you call a destructor; Rust does not
    std::mem::drop(n); // this is the way
}
```

```sh
rustc --edition 2021 dropcall.rs -o dropcall_rs
```

```output
error[E0040]: explicit use of destructor method
  --> dropcall.rs:12:7
   |
12 |     n.drop(); // C++ lets you call a destructor; Rust does not
   |       ^^^^ explicit destructor calls not allowed
   |
help: consider using `drop` function
   |
12 |     drop(n); // C++ lets you call a destructor; Rust does not
   |     +++++ ~

error: aborting due to previous error

For more information about this error, try `rustc --explain E0040`.
```

**E0040**: only the compiler calls `Drop::drop`, so a value can never be dropped twice. Use `drop(n)` to end it early.

---

## The borrow rule

Many shared borrows (`&T`) **or** one mutable borrow (`&mut T`), never both at once.

```rust borrow.rs
// rust01: the borrow checker's main rule, on the file handle.
// Many shared borrows (&T) OR one mutable borrow (&mut T), never both at once.
// Build with --cfg oops to break the rule.
use std::fs::File;
use std::io::Write;

struct FileHandle {
    file: File,
    name: &'static str,
}

fn describe(h: &FileHandle) -> &'static str {
    h.name
}

fn log(h: &mut FileHandle, s: &str) {
    h.file.write_all(s.as_bytes()).unwrap();
}

fn main() {
    let mut h = FileHandle { file: File::create("/tmp/rust01_b.txt").unwrap(), name: "b" };
    let r1 = &h; // shared borrow
    let r2 = &h; // another shared borrow: fine
    println!("{} {}", describe(r1), describe(r2));
    log(&mut h, "one\n"); // r1 and r2 are no longer used: a mutable borrow is fine now
    #[cfg(oops)]
    {
        let r3 = &h;
        log(&mut h, "two\n"); // mutable borrow while r3 is still alive
        println!("{}", describe(r3));
    }
    println!("done");
}
```

```sh
rustc --edition 2021 borrow.rs -o borrow_rs && ./borrow_rs
```

```output
b b
done
```

`log(&mut h, ...)` is fine although `r1` and `r2` are still in scope: a borrow lasts until its **last use** (non-lexical lifetimes, 2018 edition).

---

## Shared and mutable at once: E0502

```sh
rustc --edition 2021 --cfg oops borrow.rs -o borrow_oops
```

```output
error[E0502]: cannot borrow `h` as mutable because it is also borrowed as immutable
  --> borrow.rs:29:13
   |
28 |         let r3 = &h;
   |                  -- immutable borrow occurs here
29 |         log(&mut h, "two\n"); // mutable borrow while r3 is still alive
   |             ^^^^^^ mutable borrow occurs here
30 |         println!("{}", describe(r3));
   |                                 -- immutable borrow later used here

error: aborting due to previous error

For more information about this error, try `rustc --explain E0502`.
```

- the shared borrow `r3` starts, `&mut h` happens, then `r3` is used again
- this is the rule that rejects iterator invalidation (next Rust video)

---

## No dangling references: Rust

This file does **not** compile, on purpose.

```rust dangle.rs
// rust01: a reference must not outlive what it points to.
// This file does NOT compile, on purpose.
fn first_line(path: &str) -> &str {
    let text = std::fs::read_to_string(path).unwrap();
    text.lines().next().unwrap_or("")
}

fn main() {
    println!("{}", first_line("/etc/os-release"));
}
```

```sh
rustc --edition 2021 dangle.rs -o dangle_rs
```

```output
error[E0515]: cannot return value referencing local variable `text`
 --> dangle.rs:5:5
  |
5 |     text.lines().next().unwrap_or("")
  |     ----^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |     |
  |     returns a value referencing data owned by the current function
  |     `text` is borrowed here

error: aborting due to previous error

For more information about this error, try `rustc --explain E0515`.
```

**E0515**: `text` is dropped at the end of the function, so the returned slice would point into freed memory. The fix: return an owned `String`.

---

## No dangling references: C++ finds out at run time

```cpp dangle.cpp
// rust01: the same function in C++. It compiles; ASan catches it at run time.
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <string_view>

std::string_view first_line(const char* path) {
    std::ifstream in(path);
    std::stringstream ss;
    ss << in.rdbuf();
    std::string text = ss.str();
    return std::string_view(text).substr(0, text.find('\n'));
}   // text is destroyed here; the view points into freed memory

int main() {
    std::cout << first_line("/etc/os-release") << "\n";
}
```

```sh
g++ -std=c++20 -O1 -g -Wall -Wextra dangle.cpp -o dangle_cpp && ./dangle_cpp | od -c | head -3
g++ -std=c++20 -O1 -g -fsanitize=address dangle.cpp -o dangle_asan && ./dangle_asan 2>&1 | head -12
```

```output
0000000   9 300 362   m 005  \0  \0  \0 327 330   n 262   h 273 222 003
0000020   n   t   u       2   4   .   0   4   .   3       L   T   S   "
0000040  \n
=================================================================
==4270==ERROR: AddressSanitizer: heap-use-after-free on address 0x514000000040 at pc 0x7ec7c7c7f05f bp 0x7ffed0215d90 sp 0x7ffed0215538
READ of size 32 at 0x514000000040 thread T0
    #0 0x7ec7c7c7f05e in fwrite ../../../../src/libsanitizer/sanitizer_common/sanitizer_common_interceptors.inc:1110
    #1 0x7ec7c7956dc3 in std::basic_ostream<char, std::char_traits<char> >& std::__ostream_insert<char, std::char_traits<char> >(std::basic_ostream<char, std::char_traits<char> >&, char const*, long) (/lib/x86_64-linux-gnu/libstdc++.so.6+0x156dc3) (BuildId: 753c6c8608b61d4e67be8f0c890e03e0aa046b8b)
    #2 0x6135a17fb3bc in std::basic_ostream<char, std::char_traits<char> >& std::operator<< <char, std::char_traits<char> >(std::basic_ostream<char, std::char_traits<char> >&, std::basic_string_view<char, std::char_traits<char> >) /usr/include/c++/13/string_view:763
    #3 0x6135a17fb3bc in main /tmp/sl_rust01_why_rust/dangle.cpp:17
    #4 0x7ec7c742a1c9 in __libc_start_call_main ../sysdeps/nptl/libc_start_call_main.h:58
    #5 0x7ec7c742a28a in __libc_start_main_impl ../csu/libc-start.c:360
    #6 0x6135a17f95e4 in _start (/tmp/sl_rust01_why_rust/dangle_asan+0x25e4) (BuildId: 9b84f34b7a145be4fb0ea675f963343dd2a6022d)

0x514000000040 is located 0 bytes inside of 401-byte region [0x514000000040,0x5140000001d1)
```

- no warning; the plain run prints garbage bytes, then the tail of the real first line (the bytes differ on every run)
- AddressSanitizer: **heap-use-after-free**, a read of 32 bytes at `dangle.cpp:17`, the line that prints the view

---

## Cheat sheet

- every value has **one owner**; it is dropped when the owner goes out of scope (RAII, built in)
- assignment and pass-by-value **move**; a move copies the bytes and the source is gone
- no moved-from state, and **no destructor** runs for it; use after move is **E0382**
- `Copy` types (integers, plain structs) are copied; a deep copy is always an explicit `.clone()`
- a type cannot be both `Copy` and `Drop`
- drop order: `drop()` method first, then fields in **declaration** order; locals in reverse
- `std::mem::drop(x)` ends a value early; calling `x.drop()` is **E0040**
- borrows: many `&T` **or** one `&mut T`, and a borrow lasts until its last use (**E0502**)
- a reference may not outlive its value (**E0515**); return an owned value instead

Next: **rust02**, borrowing and lifetimes.
