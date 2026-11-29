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
