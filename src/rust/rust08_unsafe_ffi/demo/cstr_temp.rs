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
