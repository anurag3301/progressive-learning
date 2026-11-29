// rust01: move by default, Copy for plain values, Clone when you ask for it.
// Build with --cfg oops to use a moved String.
#[allow(dead_code)] // x and y are only printed via Debug
#[derive(Clone, Copy, Debug)]
struct Point {
    x: i32,
    y: i32,
}

fn main() {
    let n: i32 = 5;
    let m = n; // i32 is Copy: n is still usable
    println!("n={n} m={m}");

    let p = Point { x: 1, y: 2 };
    let q = p; // Point derives Copy: a bitwise copy
    println!("p={p:?} q={q:?}");

    let s = String::from("heap text");
    let t = s.clone(); // an explicit deep copy
    let u = s; // a move: s is gone
    #[cfg(oops)]
    println!("{s}");
    println!("t={t} u={u}");
}
