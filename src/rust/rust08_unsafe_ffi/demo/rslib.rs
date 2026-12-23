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
