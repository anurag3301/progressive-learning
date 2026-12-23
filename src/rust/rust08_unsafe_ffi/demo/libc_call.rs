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
