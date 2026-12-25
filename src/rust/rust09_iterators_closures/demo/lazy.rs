// lazy.rs: adapters do nothing until something asks for an item (rust09).
fn main() {
    let v = vec![1, 2, 3, 4, 5, 6];

    println!("build the chain");
    let it = v
        .iter()
        .filter(|x| { println!("  filter {x}"); *x % 2 == 0 })
        .map(|x| { println!("  map    {x}"); x * x })
        .take(2);
    println!("chain built, nothing has run yet");

    let out: Vec<i32> = it.collect();
    println!("collected {out:?}");

    // an endless range is fine, as long as somebody stops asking
    let first = (1u64..).map(|n| n * n).find(|sq| sq % 7 == 4);
    println!("first square with remainder 4 mod 7: {first:?}");

    v.iter().map(|x| println!("never printed {x}")); // warning: unused `Map`
}
