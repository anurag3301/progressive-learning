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
