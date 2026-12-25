// bad_once.rs: a closure that gives away its capture can run only once (rust09).
fn twice(f: impl Fn() -> String) -> String {
    f() + &f()
}

fn main() {
    let name = String::from("ferris");
    println!("{}", twice(|| name));
}
