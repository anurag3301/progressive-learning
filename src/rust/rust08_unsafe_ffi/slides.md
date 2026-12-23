<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
raw.rs fails to compile on purpose.
-->

---

## What you need

**rustc** (no Cargo, no crates), **g++**, **valgrind** and **strace**. These outputs are from a small VPS (2 vCPU Xeon E5-2680 v4, Ubuntu 24.04, kernel 6.8):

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

Every `.rs` file is a standalone program built with plain `rustc`. `run.sh` runs all the commands below in order.

---

## raw.rs: dereferencing needs unsafe

Creating and printing a raw pointer is safe; reading through it is not.

```rust raw.rs
// raw.rs: making a raw pointer is safe; reading through
// it is not. Does not compile, on purpose (E0133).
fn main() {
    let x = 42u32;
    let p: *const u32 = &x;   // fine: make a raw pointer
    println!("p = {:p}", p);  // fine: print the address
    let v = *p;               // error: needs unsafe
    println!("v = {v}");
}
```

```sh
rustc --edition 2021 raw.rs
```

```output
$ rustc --edition 2021 raw.rs
error[E0133]: dereference of raw pointer is unsafe and requires unsafe function or block
 --> raw.rs:7:13
  |
7 |     let v = *p;               // error: needs unsafe
  |             ^^ dereference of raw pointer
  |
  = note: raw pointers may be null, dangling or unaligned; they can violate aliasing rules and cause data races: all of these are undefined behavior

error: aborting due to previous error

For more information about this error, try `rustc --explain E0133`.
```

- Error **E0133**: only the dereference is rejected, not the pointer itself.
- The note says why: raw pointers may be null, dangling or unaligned, and can break aliasing rules.

---

## powers.rs: the five unsafe superpowers

```rust powers.rs
// powers.rs: the five unsafe superpowers
static mut CALLS: u32 = 0;

unsafe fn bump() -> u32 {       // (2)
    CALLS += 1;                 // (3)
    CALLS
}

unsafe trait Zeroable {}
unsafe impl Zeroable for u64 {} // (4)

#[repr(C)]
union Bits { f: f32, u: u32 }   // (5)

fn main() {
    let mut x = 10i32;
    let p = &mut x as *mut i32;
    unsafe {
        *p += 1;                // (1)
        println!("x = {}", *p);
        println!("bump() = {}", bump());
        println!("bump() = {}", bump());
        let b = Bits { f: 1.0 };
        println!("1.0 as bits = {:#x}", b.u);
    }
    let v = vec![1, 2, 3];
    // caller promises 1 < len
    let s = unsafe { *v.get_unchecked(1) };
    println!("get_unchecked(1) = {s}");
}
```

```sh
rustc --edition 2021 powers.rs
./powers
```

```output
$ rustc --edition 2021 powers.rs

$ ./powers
x = 11
bump() = 1
bump() = 2
1.0 as bits = 0x3f800000
get_unchecked(1) = 2
```

- (1) raw pointer deref, (2) unsafe fn call, (3) mutable static, (4) unsafe trait impl, (5) union field read.
- `0x3f800000` is the IEEE-754 bit pattern of `1.0f32`.
- `get_unchecked` is one of many unsafe std functions: no bounds check, the caller promises the index is valid.
- None of this disables the borrow checker: references inside `unsafe` follow the normal rules.

---

## dangling.rs: a use after free that compiles

```rust dangling.rs
// dangling.rs: unsafe code that compiles, runs, and is wrong.
fn main() {
    let p: *const u64 = {
        let b = Box::new(0xC0FFEEu64);
        &*b as *const u64        // a raw pointer into the box
    };                           // the box is freed here
    let v = unsafe { *p };       // use after free: UB
    println!("read {v:#x} after free");
}
```

```sh
rustc --edition 2021 -g dangling.rs
./dangling
```

```output
$ rustc --edition 2021 -g dangling.rs

$ ./dangling
read 0x5817d8186 after free
```

- No crash, but the value is not `0xc0ffee`: the allocator had reused the freed 8 bytes (the exact garbage changes from run to run).

---

## valgrind catches it

Rust uses the system `malloc` by default, so memcheck sees every allocation.

```sh
valgrind ./dangling 2>&1 | grep -E 'Invalid read|dangling::main|inside a block|free \(|after free|ERROR SUMMARY'
```

```output
$ valgrind ./dangling 2>&1 | grep -E 'Invalid read|dangling::main|inside a block|free \(|after free|ERROR SUMMARY'
==908699== Invalid read of size 8
==908699==    at 0x111375: dangling::main (dangling.rs:7)
==908699==  Address 0x4aa5b50 is 0 bytes inside a block of size 8 free'd
==908699==    at 0x484988F: free (in /usr/libexec/valgrind/vgpreload_memcheck-amd64-linux.so)
==908699==    by 0x111356: dangling::main (dangling.rs:6)
==908699==    by 0x1112FF: dangling::main (dangling.rs:4)
read 0xc0ffee after free
==908699== ERROR SUMMARY: 1 errors from 1 contexts (suppressed: 0 from 0)
```

- Invalid read at `dangling.rs:7`, of a block freed at `dangling.rs:6` (where the `Box` was dropped).
- Under valgrind the old value `0xc0ffee` is still there: same binary, different output. That is undefined behaviour.

---

## layout.rs: repr(Rust) vs repr(C)

```rust layout.rs
// layout.rs: Rust may reorder fields; #[repr(C)] keeps C's.
use std::mem::{align_of, size_of};

struct Plain { a: u8, b: u32, c: u8 }

#[repr(C)]
struct AsC { a: u8, b: u32, c: u8 }

fn main() {
    println!("Plain: size {} align {}",
             size_of::<Plain>(), align_of::<Plain>());
    println!("AsC:   size {} align {}",
             size_of::<AsC>(), align_of::<AsC>());
    let p = Plain { a: 1, b: 2, c: 3 };
    let base = &p as *const Plain as usize;
    let off = |a: usize| a - base;
    println!("Plain offsets: a={} b={} c={}",
             off(&p.a as *const u8 as usize),
             off(&p.b as *const u32 as usize),
             off(&p.c as *const u8 as usize));
    println!("Option<&u8>: {} bytes, Option<Box<u8>>: {} bytes",
             size_of::<Option<&u8>>(),
             size_of::<Option<Box<u8>>>());
}
```

```sh
rustc --edition 2021 layout.rs
./layout
```

```output
$ rustc --edition 2021 layout.rs

$ ./layout
Plain: size 8 align 4
AsC:   size 12 align 4
Plain offsets: a=4 b=0 c=5
Option<&u8>: 8 bytes, Option<Box<u8>>: 8 bytes
```

- rustc reordered `Plain` (the `u32` first): 8 bytes. `#[repr(C)]` keeps declaration order and C padding: 12 bytes.
- The default layout has no guarantees: every struct shared with C must be `#[repr(C)]`.
- `Option<&T>` and `Option<Box<T>>` are pointer-sized: `None` is the null pointer.

---

## libc_call.rs: calling C

```rust libc_call.rs
// libc_call.rs: declare two libc functions and call them.
// No crates: Rust programs on Linux already link libc.
use std::ffi::{c_char, c_int, CStr};

extern "C" {
    fn strlen(s: *const c_char) -> usize;
    fn getpid() -> c_int;
}

fn main() {
    let s = CStr::from_bytes_with_nul(b"hello, C\0").unwrap();
    // SAFETY: s is NUL-terminated and outlives the call.
    let n = unsafe { strlen(s.as_ptr()) };
    // SAFETY: getpid has no preconditions.
    let pid = unsafe { getpid() };
    println!("strlen = {n}, pid is positive: {}", pid > 0);
}
```

```sh
rustc --edition 2021 libc_call.rs
./libc_call
```

```output
$ rustc --edition 2021 libc_call.rs

$ ./libc_call
strlen = 8, pid is positive: true
```

- An `extern "C"` block declares the functions; types come from `std::ffi` (`c_char`, `c_int`).
- Every foreign call is `unsafe`: nothing checks the declaration against the real function.
- `CStr` is a borrowed NUL-terminated string, `CString` the owned one.

---

## cstr_temp.rs: a dangling CString pointer

```rust cstr_temp.rs
// cstr_temp.rs: a classic FFI mistake. The CString is a temporary, freed at the
// end of the `let` statement, so p dangles before strlen ever sees it.
use std::ffi::{c_char, CString};

extern "C" {
    fn strlen(s: *const c_char) -> usize;
}

fn main() {
    let p = CString::new("abc").unwrap().as_ptr();
    println!("{}", unsafe { strlen(p) });   // use after free
}
```

```sh
rustc --edition 2021 cstr_temp.rs
```

```output
$ rustc --edition 2021 cstr_temp.rs
warning: getting the inner pointer of a temporary `CString`
  --> cstr_temp.rs:10:42
   |
10 |     let p = CString::new("abc").unwrap().as_ptr();
   |             ---------------------------- ^^^^^^ this pointer will be invalid
   |             |
   |             this `CString` is deallocated at the end of the statement, bind it to a variable to extend its lifetime
   |
   = note: pointers do not have a lifetime; when calling `as_ptr` the `CString` will be deallocated at the end of the statement because nothing is referencing it as far as the type system is concerned
   = help: for more information, see https://doc.rust-lang.org/reference/destructors.html
   = note: `#[warn(temporary_cstring_as_ptr)]` on by default

warning: 1 warning emitted
```

- The `CString` is a temporary, freed at the end of the `let`. Bind it to a variable first: `let c = CString::new(..)?; f(c.as_ptr())`.

---

## fdlib.hpp: a C++ library with a C API

The `UniqueFd` class from the C++ track, plus four plain C functions around an opaque handle.

```cpp fdlib.hpp
// fdlib.hpp: our C++ fd library, plus a C API for others.
#pragma once
#include <sys/types.h>

#ifdef __cplusplus
#include <utility>
namespace fdlib {
class UniqueFd {                  // move-only owner of one fd
public:
    explicit UniqueFd(int fd = -1) noexcept : fd_(fd) {}
    UniqueFd(UniqueFd&& o) noexcept
        : fd_(std::exchange(o.fd_, -1)) {}
    UniqueFd& operator=(UniqueFd&& o) noexcept {
        reset(std::exchange(o.fd_, -1));
        return *this;
    }
    UniqueFd(const UniqueFd&) = delete;
    UniqueFd& operator=(const UniqueFd&) = delete;
    ~UniqueFd() { reset(); }
    int get() const noexcept { return fd_; }
    void reset(int fd = -1) noexcept;
private:
    int fd_;
};
UniqueFd open_read(const char* path);  // throws system_error
}  // namespace fdlib
extern "C" {
#endif

// The C API: no classes, no exceptions. An opaque handle.
typedef struct fdlib_file fdlib_file;
fdlib_file* fdlib_open(const char* path);  // NULL + errno
ssize_t fdlib_read(fdlib_file* f, void* buf, size_t len);
int fdlib_fd(const fdlib_file* f);
void fdlib_close(fdlib_file* f);           // NULL is fine

#ifdef __cplusplus
}
#endif
```

- Rust cannot call the class: classes, templates, exceptions and mangled names have no ABI it understands.
- The `extern "C"` part is what other languages call.

---

## fdlib.cpp: the extern "C" layer

```cpp fdlib.cpp
// fdlib.cpp: the C++ code and the extern "C" layer around it.
#include "fdlib.hpp"
#include <cerrno>
#include <fcntl.h>
#include <new>
#include <system_error>
#include <unistd.h>

namespace fdlib {
void UniqueFd::reset(int fd) noexcept {
    if (fd_ >= 0) ::close(fd_);
    fd_ = fd;
}
UniqueFd open_read(const char* path) {
    int fd = ::open(path, O_RDONLY | O_CLOEXEC);
    if (fd < 0)
        throw std::system_error(errno, std::generic_category(), path);
    return UniqueFd(fd);
}
}  // namespace fdlib

struct fdlib_file {               // opaque to C and Rust
    fdlib::UniqueFd fd;
};

extern "C" fdlib_file* fdlib_open(const char* path) {
    try {                         // no exception may escape
        return new fdlib_file{fdlib::open_read(path)};
    } catch (const std::system_error& e) {
        errno = e.code().value();
        return nullptr;
    } catch (const std::bad_alloc&) {
        errno = ENOMEM;
        return nullptr;
    }
}
extern "C" ssize_t fdlib_read(fdlib_file* f, void* buf, size_t n) {
    return ::read(f->fd.get(), buf, n);
}
extern "C" int fdlib_fd(const fdlib_file* f) {
    return f->fd.get();
}
extern "C" void fdlib_close(fdlib_file* f) {
    delete f;                     // ~UniqueFd closes the fd
}
```

```sh
g++ -std=c++20 -O2 -Wall -c fdlib.cpp -o fdlib.o
ar rcs libfdlib.a fdlib.o
nm libfdlib.a | grep ' T '
```

```output
$ g++ -std=c++20 -O2 -Wall -c fdlib.cpp -o fdlib.o

$ ar rcs libfdlib.a fdlib.o

$ nm libfdlib.a | grep ' T '
0000000000000050 T fdlib_close
0000000000000040 T fdlib_fd
00000000000000d0 T fdlib_open
0000000000000030 T fdlib_read
0000000000000000 T _ZN5fdlib8UniqueFd5resetEi
00000000000000a0 T _ZN5fdlib9open_readEPKc
```

- The C functions keep plain names; the C++ ones are mangled (`_ZN5fdlib...`).
- `fdlib_open` catches every exception and returns `NULL` with `errno` set: no exception may cross into C or Rust.
- `fdlib_close` deletes the handle: memory from C++ `new` must go back to C++ `delete`.

---

## use_fdlib.rs: a safe Rust wrapper

```rust use_fdlib.rs
// use_fdlib.rs: call the C++ fd library through its C API,
// and wrap the raw handle in a safe Rust type.
use std::ffi::{c_char, c_int, c_void, CString};
use std::io;

#[repr(C)]
struct FdlibFile {
    _private: [u8; 0],           // opaque: no visible fields
}

#[link(name = "fdlib", kind = "static")]
extern "C" {
    fn fdlib_open(path: *const c_char) -> *mut FdlibFile;
    fn fdlib_read(f: *mut FdlibFile, buf: *mut c_void,
                  len: usize) -> isize;
    fn fdlib_fd(f: *const FdlibFile) -> c_int;
    fn fdlib_close(f: *mut FdlibFile);
}

/// Safe wrapper: owns the handle, closes it exactly once.
pub struct File {
    raw: *mut FdlibFile,         // never null in a File
}

impl File {
    pub fn open(path: &str) -> io::Result<File> {
        let c = CString::new(path)?;  // adds the NUL byte
        // SAFETY: c is NUL-terminated and outlives the call.
        let raw = unsafe { fdlib_open(c.as_ptr()) };
        if raw.is_null() {
            return Err(io::Error::last_os_error()); // errno
        }
        Ok(File { raw })
    }
    pub fn fd(&self) -> i32 {
        // SAFETY: self.raw is a live handle.
        unsafe { fdlib_fd(self.raw) }
    }
    pub fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
        let (p, len) = (buf.as_mut_ptr().cast(), buf.len());
        // SAFETY: buf is valid for len bytes; &mut = no alias.
        let n = unsafe { fdlib_read(self.raw, p, len) };
        if n < 0 {
            return Err(io::Error::last_os_error());
        }
        Ok(n as usize)
    }
}

impl Drop for File {
    fn drop(&mut self) {
        // SAFETY: raw came from fdlib_open; closed only here.
        unsafe { fdlib_close(self.raw) }
    }
}

fn main() {
    let mut f = File::open("hello.txt").expect("open");
    let mut buf = [0u8; 64];
    let n = f.read(&mut buf).expect("read");
    let text = String::from_utf8_lossy(&buf[..n]);
    println!("fd {} read {} bytes: {:?}", f.fd(), n, text);
    drop(f);  // Drop -> fdlib_close -> ~UniqueFd -> close()

    if let Err(e) = File::open("missing.txt") {
        println!("missing.txt: {e}");
    }
    if let Err(e) = File::open("bad\0name") {
        println!("bad\\0name: {e}");
    }
}
```

```sh
printf 'hi from a file\n' > hello.txt
rustc --edition 2021 -O use_fdlib.rs -L . -l stdc++
./use_fdlib
```

```output
$ printf 'hi from a file\n' > hello.txt

$ rustc --edition 2021 -O use_fdlib.rs -L . -l stdc++

$ ./use_fdlib
fd 3 read 15 bytes: "hi from a file\n"
missing.txt: No such file or directory (os error 2)
bad\0name: data provided contains a nul byte
```

- `FdlibFile` is an opaque type: a `#[repr(C)]` struct with a zero-sized private field.
- `File` owns the handle; `Drop` calls `fdlib_close` exactly once. Callers never see a raw pointer.
- `errno` travels from `open`, through a C++ exception and the C layer, into `io::Error`.
- `-l stdc++` links the C++ runtime that fdlib needs.

---

## strace: the real syscalls

```sh
strace -e trace=openat,read,close ./use_fdlib 2>&1 | sed -n '/hello.txt/,$p'
```

```output
$ strace -e trace=openat,read,close ./use_fdlib 2>&1 | sed -n '/hello.txt/,$p'
openat(AT_FDCWD, "hello.txt", O_RDONLY|O_CLOEXEC) = 3
read(3, "hi from a file\n", 64)         = 15
fd 3 read 15 bytes: "hi from a file\n"
close(3)                                = 0
openat(AT_FDCWD, "missing.txt", O_RDONLY|O_CLOEXEC) = -1 ENOENT (No such file or directory)
missing.txt: No such file or directory (os error 2)
bad\0name: data provided contains a nul byte
+++ exited with 0 +++
```

- One `openat` with `O_CLOEXEC` (from the C++ code), one `read` of 15 bytes.
- `close(3)` happens at the explicit `drop(f)`: Rust `Drop` -> `fdlib_close` -> `~UniqueFd`.

---

## rslib.rs: Rust called from C++

```rust rslib.rs
// rslib.rs: Rust functions with the C ABI, built as a
// static library for C++ (rustc --crate-type staticlib).
use std::ffi::{c_char, c_int, CStr};
use std::panic;

/// Adler-32 checksum of len bytes at data.
#[no_mangle]
pub extern "C" fn rs_adler32(data: *const u8, len: usize) -> u32 {
    if data.is_null() {
        return 1;
    }
    // SAFETY: the caller promises len readable bytes.
    let bytes = unsafe { std::slice::from_raw_parts(data, len) };
    let (mut a, mut b) = (1u32, 0u32);
    for &x in bytes {
        a = (a + x as u32) % 65521;
        b = (b + a) % 65521;
    }
    (b << 16) | a
}

/// Parse a port; -1 on bad input. No panic may reach C++.
#[no_mangle]
pub extern "C" fn rs_parse_port(s: *const c_char) -> c_int {
    let r = panic::catch_unwind(|| {
        // SAFETY: the caller passes a NUL-terminated string.
        let text = unsafe { CStr::from_ptr(s) };
        let port: u16 = text.to_str().unwrap().parse().unwrap();
        port as c_int            // the unwrap panics on "99999"
    });
    r.unwrap_or(-1)
}
```

```sh
rustc --edition 2021 -O --crate-type staticlib --print native-static-libs rslib.rs
nm librslib.a 2>/dev/null | grep ' T rs_'
```

```output
$ rustc --edition 2021 -O --crate-type staticlib --print native-static-libs rslib.rs
note: Link against the following native artifacts when linking against this static library. The order and any duplication can be significant on some platforms.

note: native-static-libs: -lgcc_s -lutil -lrt -lpthread -lm -ldl -lc

$ nm librslib.a 2>/dev/null | grep ' T rs_'
0000000000000000 T rs_adler32
0000000000000000 T rs_parse_port
```

- `#[no_mangle]` keeps the names plain; `extern "C"` gives them the C calling convention.
- `--print native-static-libs` lists what a C linker must add; `g++` already linked them on this system.
- `catch_unwind` stops the panic at the boundary. In Rust 1.75 a panic unwinding out of `extern "C"` is undefined behaviour (newer releases abort instead).

---

## main.cpp: the C++ caller

```cpp main.cpp
// main.cpp: a C++ program calling the Rust static library.
#include <cstdint>
#include <cstdio>
#include <cstring>

extern "C" {                     // what rslib.rs exports
uint32_t rs_adler32(const uint8_t* data, size_t len);
int rs_parse_port(const char* s);
}

int main() {
    const char* msg = "Wikipedia";
    auto* bytes = reinterpret_cast<const uint8_t*>(msg);
    std::printf("adler32(\"%s\") = 0x%08x\n", msg,
                rs_adler32(bytes, std::strlen(msg)));
    std::printf("parse_port(\"8080\")  = %d\n", rs_parse_port("8080"));
    std::printf("parse_port(\"99999\") = %d\n", rs_parse_port("99999"));
    std::printf("still running after the panic\n");
}
```

```sh
g++ -std=c++20 -O2 main.cpp -L . -lrslib -o main
./main
ls -l librslib.a libfdlib.a main
```

```output
$ g++ -std=c++20 -O2 main.cpp -L . -lrslib -o main

$ ./main
thread '<unnamed>' panicked at rslib.rs:28:56:
called `Result::unwrap()` on an `Err` value: ParseIntError { kind: PosOverflow }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
adler32("Wikipedia") = 0x11e60398
parse_port("8080")  = 8080
parse_port("99999") = -1
still running after the panic

$ ls -l librslib.a libfdlib.a main
-rw-rw-r-- 1 anurag anurag    11238 Dec 24 04:10 libfdlib.a
-rw-rw-r-- 1 anurag anurag 55940390 Dec 24 04:10 librslib.a
-rwxrwxr-x 1 anurag anurag 14127288 Dec 24 04:10 main
```

- Adler-32 of `Wikipedia` is `0x11e60398`, the value in the Wikipedia article.
- `99999` overflows `u16`: the panic is caught, the function returns `-1`, and the program keeps running.
- The panic message prints first: stderr is unbuffered, stdout to a pipe is buffered.
- The static library bundles the Rust standard library: 56 MB here.

---

## Cheat sheet

- `unsafe` unlocks five operations: raw pointer deref, unsafe fn calls, mutable statics, unsafe trait impls, union fields.
- It does not switch off the borrow checker; getting it wrong is undefined behaviour, as in C++.
- Test unsafe code under valgrind or sanitizers.
- Structs crossing the boundary: `#[repr(C)]`. Opaque handles: a zero-sized `#[repr(C)]` struct.
- C++ for other languages: a thin `extern "C"` layer that catches every exception.
- Rust side: wrap raw handles in a safe type with `Drop`; a `// SAFETY:` comment on every unsafe block.
- Free memory with the allocator that made it.
- Rust for C++: `#[no_mangle] pub extern "C" fn`, `--crate-type staticlib`, `catch_unwind` at the edge.
- Real projects generate declarations: bindgen, cbindgen, cxx.

Next: **rust09_iterators_closures**, iterators and closures.
