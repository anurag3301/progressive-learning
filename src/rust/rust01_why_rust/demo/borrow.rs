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
