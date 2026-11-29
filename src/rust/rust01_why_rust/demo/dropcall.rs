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
