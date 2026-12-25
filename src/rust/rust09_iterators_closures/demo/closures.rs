// closures.rs: what a closure is, and Fn / FnMut / FnOnce (rust09).
use std::mem::size_of_val;

fn call_fn(f: impl Fn(i32) -> i32) -> i32 { f(1) + f(2) }
fn call_fn_mut(mut f: impl FnMut(i32)) { f(1); f(2); }
fn call_fn_once(f: impl FnOnce() -> String) -> String { f() }

// the same thing as |x| x + n, written by hand
struct AddN<'a> { n: &'a i32 }
impl AddN<'_> {
    fn call(&self, x: i32) -> i32 { x + *self.n }
}

fn adder(n: i32) -> impl Fn(i32) -> i32 { move |x| x + n }

fn pipeline() -> Vec<Box<dyn Fn(i32) -> i32>> {
    vec![Box::new(|x| x + 1), Box::new(|x| x * 10), Box::new(adder(5))]
}

fn main() {
    let n = 10;
    let add = |x| x + n;                    // reads n: borrows it. Fn
    println!("closure {}, by hand {}", add(1), AddN { n: &n }.call(1));
    println!("Fn:     {}", call_fn(add));

    let mut total = 0;
    call_fn_mut(|x| total += x);            // changes total: &mut. FnMut
    println!("FnMut:  total = {total}");

    let name = String::from("ferris");
    let give = || name;                     // moves name out. FnOnce
    println!("FnOnce: {}", call_fn_once(give));

    // the size of a closure is the size of what it captured
    let (a, s) = (7i64, String::from("text"));
    println!("captures nothing:       {} bytes", size_of_val(&|x: i32| x + 1));
    println!("borrows an i64:         {} bytes", size_of_val(&|| a + 1));
    println!("moves an i64:           {} bytes", size_of_val(&move || a + 1));
    println!("borrows a String:       {} bytes", size_of_val(&|| s.len()));
    let owns = move || s.len();
    println!("moves a String:         {} bytes", size_of_val(&owns));
    println!("still callable twice:   {} {}", owns(), owns());   // move, and still Fn

    let r = pipeline().iter().fold(1, |acc, f| f(acc));
    println!("boxed pipeline(1):      {r}");
}
