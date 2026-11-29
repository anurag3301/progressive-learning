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
